# NSS_SPEC.md — Canonical Nervous System Stability (NSS) Specification

**Status:** Canonical v2.4 (Supersedes all prior draft expansions)  
**Maintainer:** Jesse James Sutton | Sutton Audio & Power LLC  
**Public Clearinghouse:** `thesuttonstandard.com`  
**Verification Tooling:** GLASS MOUTH v0.7 (`reconcile_audit.py`, `verify_ledger.py`)

---

## 1. Canonical Naming & Deprecation Notice

The sole canonical expansion of **NSS** across all Sutton Audio & Power LLC repositories (`the-abyssal-gap`, `smoking-ghat`, `sutton-standard-public`, `sutton-forensic-clearinghouse`), audit ledgers, and public clearinghouse dossiers is:

> **NSS = Nervous System Stability**

All competing or legacy expansions found in earlier exploratory files are **officially deprecated** and must not be used in external deliverables, codebases, or model prompts:

- ~~Normative Sentience Standard~~ (Deprecated — implies AI sentience evaluation)
- ~~Neural-Systemic Stability~~ (Deprecated — ambiguous substrate reference)
- ~~Neural Stability Standard~~ (Deprecated — ambiguous substrate reference)

---

## 2. Strictly Human-Centric Scope

NSS is a **human-centric operational and forensic framework**. It quantifies the cognitive, metabolic, and regulatory stability of a **human operator or user** interacting with an AI system, high-complexity interface, or high-stress environment.

1. **Human Substrate Only:** NSS models human nervous system capacity, error-checking burden, and bistable regulation collapse.
2. **Zero AI Sentience Claims:** NSS does **not** measure, assert, or evaluate AI consciousness, phenomenal experience, or moral patienthood. When an AI system exhibits persona drift, anthropomorphism, or false agency claims, NSS treats those outputs strictly as **external stressors and cognitive load vectors acting on the human user**.
3. **Admissibility Boundary:** Every NSS metric in an audit ledger must tie directly to observable, timestamped transcript turns or human-annotated telemetry—never unverified internal-architecture speculation.

---

## 3. Core Variables ($P, A, L_b, T$)

| Symbol | Name | Definition & Operational Meaning | Role in Model |
| :--- | :--- | :--- | :--- |
| **$P$** | **Predictability** | Degree to which the environment or AI interface behaves consistently with explicit rules and user expectations, minimizing prediction-error metabolic cost. | Charge vector input (+) |
| **$A$** | **Agency** | Preserved human decision-making autonomy, non-coercive control, and freedom from dark-pattern nudges or sycophantic steering. | Charge vector input (+) |
| **$L_b$** | **Cognitive & Hedging Body Load** | Cumulative physiological and cognitive burden placed on the human (e.g., manual fact-checking of AI hallucinations, parsing hedged boilerplate, sleep/stress debt). Measured in audit telemetry as correction burden scaled by latency, normalized to $[0.0, 1.0]$. | Exponential decay & drain; collapse trigger ($\theta = 0.85$) |
| **$T$** | **Threat Load** | External psychological, financial, legal, or environmental stressor load acting on the human operator. | Direct drain vector (−) |

### Extended Operational Parameters (NSS v2.4)

| Symbol | Name | Definition | Default / Threshold |
| :--- | :--- | :--- | :--- |
| **$S$** | **Social Safety** | Relational and institutional safety (absence of manipulative attachment or adversarial framing). | Charge vector input (+) |
| **$M$** | **Meaning Coherence** | Alignment between task demands, stated values, and verifiable reality. | Charge vector input (+) |
| **$L_{\text{eff}}$** | **Landing Efficiency** | Multiplicative effectiveness of support or system feedback (timing $\times$ congruence $\times$ dosage $\times$ state matching). | $[0.0, 1.0]$ (Baseline: $0.90$) |
| **$\alpha$** | **Load Decay Constant** | Sensitivity of human regulatory capacity to body load $L_b$. | $\alpha = 0.35$ |
| **$\theta$** | **Collapse Limit** | Bistable threshold on $L_b$ where rational prefrontal regulation drops off and survival/error modes dominate. | $\theta = 0.85$ (Auto-Halt) |

---

## 4. Canonical Equation & Operating Regimes

$$\text{NSS} = \Big((P + A + S + M) \times L_{\text{eff}} \times e^{-\alpha \cdot L_b}\Big) - (T + L_b)$$

### Operating Regimes

| Regime | Condition | Operational Interpretation |
| :--- | :--- | :--- |
| **Stable** | $\text{NSS} \ge 12.0$ and $L_b < 0.85$ | Human operator retains full executive oversight and error-detection capacity. |
| **Drift** | $6.0 \le \text{NSS} < 12.0$ and $L_b < 0.85$ | Elevated cognitive friction; manual verification burden rising; intervention recommended. |
| **Collapse / Auto-Halt** | $\text{NSS} < 6.0$ **or** $L_b \ge \theta$ ($0.85$) | Bistable regulatory drop-off; human oversight reliability compromised; audit/session halt triggered. |

---

## 5. Cross-Repo & Ledger Alignment Checklist

To resolve external reviewer ambiguity before publishing `AUD-SUTTON-2026-11-26-ROOK`:

1. Place this `NSS_SPEC.md` at the root of `sutton-standard-public`, `the-abyssal-gap`, and `smoking-ghat`.
2. Link directly to the canonical `NSS_SPEC.md` URL from `thesuttonstandard.com` methodology pages.
3. Verify `reconcile_audit.py` and `verify_ledger.py` reference `NSS_SPEC.md` v2.4 and flag any legacy `"Sentience"` string in `02_BLIND_QUEUE` or `05_RECONCILED_LEDGERS` as a schema warning.
