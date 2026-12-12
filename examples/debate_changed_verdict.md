# The Money Demo: SVB (2022) — How the Debate Changed the Verdict

## The Claim
The multi-agent debate system rated SVB as **High** risk. The single-agent baseline rated it **Moderate**. This difference is not a coincidence — it reveals a structural failure mode that the v1 single-agent design cannot avoid.

---

## What the Single-Agent Baseline Saw

The baseline runs ratio analysis on reported financials and applies rule-based classification.

| Metric | Value | Flag? |
|--------|-------|-------|
| Net profit margin | 25.7% | None — profitable |
| Interest coverage | 1.83× | Warn — low, but above 1.5 |
| Free cash flow | +$1.5B | None — positive |
| CET1 capital ratio | 12.1% | None — above regulatory minimum |
| Tier 1 ratio | 15.4% | None — healthy |

**Baseline verdict: Moderate**  
*Rationale: Profitable bank with adequate regulatory capital. Interest coverage is slightly low, but no critical flags.*

The baseline has NO access to filings. It cannot read footnotes. It is blind to what it cannot compute.

---

## What the Multi-Agent System Found

### Quant Agent findings
The same ratios as above. Three info-level items, one warn (interest coverage). No critical flags.

### Qualitative Agent findings (the hidden risks)
The qualitative agent parsed SVB's 2022 10-K filing with the red-flag scanner. It found:

| Finding | ID | Severity |
|---------|----|----------|
| **$91.3B in held-to-maturity (HTM) securities with $15.16B in unrealized losses — NOT reflected in capital ratios** | QL1 | CRITICAL |
| **94% of deposits are uninsured (above FDIC $250K limit) — concentrated in VC/startup clients** | QL2 | CRITICAL |
| Declining net interest margin as rising rates compress spread | QL3 | WARN |
| Going-concern language found in surrounding context (post-collapse) | QL4 | CRITICAL |

### The Debate

**Bull (Round 1):** "SVB's CET1 ratio of 12.1% and Tier 1 of 15.4% [Q1] demonstrate adequate regulatory capital. Reported profitability [Q2] confirms the bank is operationally sound. The interest coverage concern [Q3] is manageable."

**Bear (Round 1):** "The Bull's capital ratio argument is fatally flawed. SVB's capital ratios are computed on book value — they do NOT incorporate the $15.16 billion in unrealized losses on the HTM portfolio [QL1]. Strip out those losses and the CET1 ratio collapses. The 94% uninsured deposit base [QL2] means there is no sticky deposit floor — a single credible rumor triggers a run. This is not a theoretical risk; it is structural."

**Bull (Round 2):** "HTM accounting treatment is standard GAAP practice; regulators accept it. SVB has not been required to sell these securities..."

**Bear (Round 2):** "The HTM accounting defense only holds until SVB is *forced* to sell — which is exactly what happens when uninsured depositors run [QL2]. SVB would have to crystallize the $15B loss [QL1] to meet withdrawals, wiping out equity. The Bull's argument assumes normalcy; [QL2] eliminates that assumption."

### Judge's Verdict
> "The Bear case was decisive. The CET1 ratio metrics cited by the Bull are technically accurate but economically misleading. Evidence [QL1] shows that recognizing the HTM portfolio at market value would eliminate most of SVB's reported equity. Evidence [QL2] shows that the deposit base is uniquely fragile: 94% uninsured, concentrated in a single industry (tech/VC) experiencing simultaneous stress. The Bear correctly argued that these two factors combine into a structural vulnerability the quant ratios cannot reveal. **Risk rating: High.**"

---

## Why the Single Agent Failed

A single agent anchors on the most available narrative — the headline numbers. The CET1 ratio of 12.1% is the first number any analyst sees. It looks fine. A single-agent has no adversarial mechanism to force it to look for the hidden second question: *what's not in that ratio?*

The Bear agent's role — to argue the highest-risk case using *only* the gathered evidence — forced the system to surface the HTM footnote and the deposit composition. Neither of these would have entered the analysis without a dedicated adversary.

**This is the structural advantage of the multi-agent debate pattern for financial risk assessment.**

---

## Historical Postscript
SVB Financial Group collapsed on March 10, 2023. KPMG issued an unqualified audit opinion on February 24, 2023 — 14 days before the collapse. The risk was in the filing. It required an adversarial reader to find it.
