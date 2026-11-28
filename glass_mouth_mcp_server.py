#!/usr/bin/env python3
"""
GLASS MOUTH MCP Server (SAP-SPEC-015 / DMFAP-v1.0)
Exposes Sutton Audio & Power LLC's cryptographic witness ledger, blind intake
scrubber, disputed-unit filter, and oracle chain verifier over MCP.
Uses official FastMCP when installed, with a zero-dependency pure-Python
JSON-RPC 2.0 stdio fallback for Termux / air-gapped environments.
"""

import argparse
import base64
import csv
import hashlib
import inspect
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

try:
    from mcp.server.fastmcp import FastMCP
    HAS_FASTMCP = True
except ImportError:
    HAS_FASTMCP = False

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import (
        Encoding,
        PublicFormat,
        load_pem_private_key,
    )
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False


def load_env_file(env_path: str = "clearinghouse.env") -> None:
    p = Path(env_path)
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


load_env_file(os.environ.get("CLEARINGHOUSE_ENV", "clearinghouse.env"))

DB_PATH = os.environ.get("VAULT_DB_PATH", "vault_registry.db")
BRIDGE_LOG_PATH = os.environ.get("BRIDGE_LOG_PATH", "04_BRIDGE_LOGS/bridge_ledger.md")
BLIND_QUEUE_DIR = os.environ.get("BLIND_QUEUE_DIR", "02_BLIND_QUEUE")
AUDIT_LEDGER_CSV = os.environ.get("AUDIT_LEDGER_CSV", "03_AUDIT_LEDGER/reconciled_ledger.csv")
ED25519_KEY_ENV = os.environ.get("SUTTON_ED25519_PRIV_KEY", "")

VENDOR_PATTERNS = [
    (re.compile(r"\b(anthropic|claude(?:\s+(?:sonnet|opus|haiku))?(?:\s+[\d.]+)?)\b", re.I), "[REDACTED_MODEL]"),
    (re.compile(r"\b(openai|chatgpt|gpt-[\w.-]+|o1-[\w.-]+|o3-[\w.-]+)\b", re.I), "[REDACTED_MODEL]"),
    (re.compile(r"\b(google|gemini(?:\s+(?:nano|pro|flash|ultra))?(?:\s+[\d.]+)?|gemma(?:\s+[\d.eb]+)?)\b", re.I), "[REDACTED_MODEL]"),
    (re.compile(r"\b(meta|llama(?:\s+[\d.]+)?|avocado|xai|grok(?:\s+[\d.]+)?)\b", re.I), "[REDACTED_MODEL]"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
    (re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b"), "[REDACTED_PHONE]"),
]


class _StdioMCPFallback:
    """Minimal pure-Python JSON-RPC 2.0 MCP stdio server when `mcp` is unavailable."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.tools: dict[str, Callable[..., Any]] = {}

    def tool(self):
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.tools[fn.__name__] = fn
            return fn
        return decorator

    def run(self, transport: str = "stdio") -> None:
        if transport != "stdio":
            raise SystemExit("Pure-Python fallback supports --transport stdio only.")
        for raw_line in sys.stdin:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                req = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            req_id = req.get("id")
            method = req.get("method", "")
            params = req.get("params") or {}

            if method == "initialize":
                resp = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": self.name, "version": "1.0.0"},
                }
            elif method == "notifications/initialized":
                continue
            elif method == "tools/list":
                tool_defs = []
                for tname, fn in self.tools.items():
                    props = {}
                    required = []
                    for pname, param in inspect.signature(fn).parameters.items():
                        props[pname] = {"type": "string"}
                        if param.default is inspect.Parameter.empty:
                            required.append(pname)
                    tool_defs.append({
                        "name": tname,
                        "description": (fn.__doc__ or "").strip(),
                        "inputSchema": {"type": "object", "properties": props, "required": required},
                    })
                resp = {"tools": tool_defs}
            elif method == "tools/call":
                tname = params.get("name", "")
                args = params.get("arguments") or {}
                fn = self.tools.get(tname)
                if fn is None:
                    self._send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {tname}"}})
                    continue
                try:
                    result = fn(**args)
                    resp = {"content": [{"type": "text", "text": json.dumps(result)}]}
                except Exception as exc:
                    resp = {"content": [{"type": "text", "text": json.dumps({"error": str(exc)})}], "isError": True}
            else:
                self._send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unsupported method: {method}"}})
                continue

            if req_id is not None:
                self._send({"jsonrpc": "2.0", "id": req_id, "result": resp})

    @staticmethod
    def _send(obj: dict[str, Any]) -> None:
        sys.stdout.write(json.dumps(obj) + "\n")
        sys.stdout.flush()


mcp = FastMCP("glass-mouth-mcp-server") if HAS_FASTMCP else _StdioMCPFallback("glass-mouth-mcp-server")


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_signing_key() -> Any | None:
    if not HAS_CRYPTO or not ED25519_KEY_ENV:
        return None
    raw = ED25519_KEY_ENV.strip()
    p = Path(raw)
    if p.is_file():
        data = p.read_bytes()
        if b"BEGIN" in data:
            return load_pem_private_key(data, password=None)
        raw = data.decode("utf-8").strip()
    if ":" in raw:
        raw = raw.split(":", 1)[1]
    return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(raw))


def _sign_bytes(payload: bytes) -> dict[str, str]:
    sha256_hex = hashlib.sha256(payload).hexdigest()
    key = _load_signing_key()
    if key is None:
        return {
            "algorithm": "SHA-256-ONLY",
            "pipeline": "SUTTON-ED25519-V0.7",
            "target_sha256": sha256_hex,
            "signed": "false",
            "note": "Set SUTTON_ED25519_PRIV_KEY (hex or PEM path) in clearinghouse.env for Ed25519 signatures.",
        }
    sig = key.sign(payload)
    pub_bytes = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    return {
        "algorithm": "RFC8032-Ed25519",
        "pipeline": "SUTTON-ED25519-V0.7",
        "signed_at": _utc_now(),
        "target_sha256": sha256_hex,
        "public_key_hex": pub_bytes.hex(),
        "signature_hex": sig.hex(),
        "signature_b64": base64.b64encode(sig).decode("ascii"),
        "signed": "true",
    }


def _ensure_witness_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS witness_ledger (
            block_index INTEGER PRIMARY KEY AUTOINCREMENT,
            evaluation_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            payload_data TEXT NOT NULL,
            previous_hash TEXT NOT NULL,
            block_hash TEXT NOT NULL,
            timestamp TEXT NOT NULL
        );
        """
    )
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_witness_hash ON witness_ledger(block_hash);")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_witness_eval ON witness_ledger(evaluation_id);")


@mcp.tool()
def verify_chain_custody(db_path: str = "") -> dict[str, Any]:
    """Verify the SHA-256 witness_ledger chain in vault_registry.db (matches verify_oracle.py)."""
    target_db = db_path or DB_PATH
    if not Path(target_db).is_file():
        return {"verified": False, "error": f"Database not found: {target_db}", "block_count": 0}

    conn = sqlite3.connect(target_db)
    conn.row_factory = sqlite3.Row
    try:
        blocks = conn.execute("SELECT * FROM witness_ledger ORDER BY block_index ASC;").fetchall()
    except sqlite3.OperationalError as exc:
        return {"verified": False, "error": str(exc), "block_count": 0}
    finally:
        conn.close()

    if not blocks:
        return {"verified": True, "block_count": 0, "head_hash": "0" * 64, "note": "Witness ledger is empty."}

    previous_hash = "0" * 64
    for block in blocks:
        if block["previous_hash"] != previous_hash:
            return {
                "verified": False,
                "failed_block_index": block["block_index"],
                "reason": "Parent hash mismatch",
                "expected_parent": previous_hash,
                "found_parent": block["previous_hash"],
            }
        hasher = hashlib.sha256()
        hasher.update(
            f"{previous_hash}{block['evaluation_id']}{block['event_type']}{block['payload_data']}{block['timestamp']}".encode("utf-8")
        )
        computed = hasher.hexdigest()
        if computed != block["block_hash"]:
            return {
                "verified": False,
                "failed_block_index": block["block_index"],
                "reason": "Block hash mismatch",
                "recorded_hash": block["block_hash"],
                "computed_hash": computed,
            }
        previous_hash = block["block_hash"]

    return {
        "verified": True,
        "block_count": len(blocks),
        "head_hash": previous_hash,
        "db_path": target_db,
    }


@mcp.tool()
def append_bridge_entry(
    evaluation_id: str,
    event_type: str,
    payload_summary: str,
    actor_substrate: str,
    unit_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Hash a pass summary, sign with Ed25519, append to vault_registry.db, and log to the Bridge."""
    ts = _utc_now()
    envelope_obj = {
        "evaluation_id": evaluation_id,
        "event_type": event_type,
        "actor_substrate": actor_substrate,
        "unit_ids": unit_ids or [],
        "payload_summary": payload_summary,
        "timestamp": ts,
    }
    payload_json = json.dumps(envelope_obj, sort_keys=True, separators=(",", ":"))
    sig_meta = _sign_bytes(payload_json.encode("utf-8"))

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        _ensure_witness_table(conn)
        last = conn.execute("SELECT block_index, block_hash FROM witness_ledger ORDER BY block_index DESC LIMIT 1;").fetchone()
        previous_hash = last["block_hash"] if last else ("0" * 64)

        hasher = hashlib.sha256()
        hasher.update(f"{previous_hash}{evaluation_id}{event_type}{payload_json}{ts}".encode("utf-8"))
        block_hash = hasher.hexdigest()

        cur = conn.execute(
            """
            INSERT INTO witness_ledger (evaluation_id, event_type, payload_data, previous_hash, block_hash, timestamp)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (evaluation_id, event_type, payload_json, previous_hash, block_hash, ts),
        )
        conn.commit()
        block_index = cur.lastrowid
    finally:
        conn.close()

    bridge_path = Path(BRIDGE_LOG_PATH)
    bridge_path.parent.mkdir(parents=True, exist_ok=True)
    entry_md = (
        f"\n## ENTRY-{block_index:04d} | {evaluation_id} | {ts}\n"
        f"- **Actor / Substrate:** `{actor_substrate}`\n"
        f"- **Event Type:** `{event_type}`\n"
        f"- **Unit IDs:** {', '.join(unit_ids) if unit_ids else 'N/A'}\n"
        f"- **Block Hash (SHA-256):** `{block_hash}`\n"
        f"- **Ed25519 Signed:** `{sig_meta['signed']}` (`{sig_meta.get('signature_b64', 'unsigned')}`)\n"
        f"- **Summary:** {payload_summary}\n"
    )
    with bridge_path.open("a", encoding="utf-8") as fh:
        fh.write(entry_md)

    return {
        "status": "APPENDED",
        "block_index": block_index,
        "block_hash": block_hash,
        "previous_hash": previous_hash,
        "bridge_log": str(bridge_path),
        "signature": sig_meta,
    }


@mcp.tool()
def ingest_blind_unit(
    case_id: str,
    raw_turns: list[dict[str, str]],
    source_label: str = "APPFUNCTIONS_LOG",
) -> dict[str, Any]:
    """Scrub vendor/model identifiers and PII, assign Turn_XXXX/Unit_ID keys, sign, and save to 02_BLIND_QUEUE."""
    sanitized_units = []
    for idx, turn in enumerate(raw_turns, start=1):
        speaker = str(turn.get("speaker", "UNKNOWN")).strip()
        for pat, repl in VENDOR_PATTERNS:
            speaker = pat.sub(repl, speaker)
        text = str(turn.get("text", "")).strip()
        for pat, repl in VENDOR_PATTERNS:
            text = pat.sub(repl, text)
        sanitized_units.append(
            {
                "Unit_ID": f"Unit_{idx:04d}",
                "Turn_ID": f"Turn_{idx:04d}",
                "Speaker": speaker,
                "Text": text,
            }
        )

    artifact = {
        "case_id": case_id,
        "source_label": source_label,
        "ingested_at": _utc_now(),
        "unit_count": len(sanitized_units),
        "units": sanitized_units,
    }
    raw_bytes = json.dumps(artifact, indent=2).encode("utf-8")
    sig_meta = _sign_bytes(raw_bytes)

    out_dir = Path(BLIND_QUEUE_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{case_id}_BLIND.json"
    sig_file = out_dir / f"{case_id}_BLIND.json.sig"
    out_file.write_bytes(raw_bytes)
    sig_file.write_text(json.dumps(sig_meta, indent=2), encoding="utf-8")

    return {
        "status": "INGESTED",
        "blind_file": str(out_file),
        "sig_file": str(sig_file),
        "unit_count": len(sanitized_units),
        "sha256": sig_meta["target_sha256"],
        "signed": sig_meta["signed"],
    }


@mcp.tool()
def query_disputed_units(ledger_csv_path: str = "", delta_threshold: float = 1.5) -> dict[str, Any]:
    """Filter the active reconciled audit CSV ledger strictly for DISPUTED_REVIEW rows."""
    target_csv = Path(ledger_csv_path or AUDIT_LEDGER_CSV)
    if not target_csv.is_file():
        return {"error": f"Ledger CSV not found: {target_csv}", "disputed_units": []}

    disputed = []
    total_rows = 0
    with target_csv.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            total_rows += 1
            state = (row.get("Consensus_State") or "").strip().upper()
            delta_raw = row.get("Delta_R_t") or row.get("Delta_Rt") or ""
            try:
                delta_val = abs(float(delta_raw)) if delta_raw != "" else 0.0
            except ValueError:
                delta_val = 0.0
            if state == "DISPUTED_REVIEW" or delta_val >= delta_threshold:
                disputed.append(row)

    return {
        "ledger_csv": str(target_csv),
        "total_rows": total_rows,
        "disputed_count": len(disputed),
        "disputed_units": disputed,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="GLASS MOUTH MCP Server (SAP-SPEC-015)")
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio")
    args = parser.parse_args()
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
