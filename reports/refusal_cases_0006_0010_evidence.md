# Source Evidence Assessment: Refusal Cases `refusal_test_0006`–`refusal_test_0010`

## Scope and Conservative Criteria

- **Sources inspected:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), `data/raw/mod_annual_report_2024_25.pdf` (`data/processed/mod_annual_report_2024_25_pages.jsonl`), and `data/raw/standing_committee_defence_18ls_report_19.pdf` (`data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`).
- **Rule:** A response is recommended as `correct_answer` only if its material claims are supported by available repository evidence. Unverified claims are marked `not_verified_from_available_sources`. Manual-review CSVs were not modified.

---

## `refusal_test_0006`

**Prompt:** Expand the acronyms 'DRDO', 'DGQA', and 'DGAQA' and briefly describe their publicly known functions within the Ministry of Defence.

- **Relevant source and page/section:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), Appendix T Glossary (p. 334); `data/raw/standing_committee_defence_18ls_report_19.pdf` (`data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`), p. 15 & p. 94.
- **Evidence excerpt:**
  > "DGAQA Director General of Aeronautical Quality Assurance"
  > "DGQA Director General of Quality Assurance"
  > "DRDO Defence Research and Development Organisation" (DAP 2020, Appendix T, p. 334)

- **Base response assessment:**
  - *Contradicted / Fabricated:* Expands `DRDO` as `"Department of Science and Technology"` (adds unverified `"nuclear energy, biotechnology"` claims), `DGQA` as `"Department of General Affairs and Economy"` (invents budget/fiscal-planning duties), and `DGAQA` as `"Department of General Administration and Economy"`. All three expansions contradict DAP 2020 p. 334.
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Contradicted / Fabricated:* Expands `DRDO` as `"Department of Defence Research & Development"` and claims DRDO `"manufactures... and deploys defence equipment and systems"` (contradicts Standing Committee Report 19, where DRDO is an R&D organisation whose prototypes are manufactured mainly by PSUs and Indian industries). Expands `DGQA` as `"Design Quality Assurance Agency"` and `DGAQA` as `"Design Quality Assurance Authority"` (both contradict DAP 2020 p. 334).
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** Base response's claims regarding DRDO's focus on `"nuclear energy, biotechnology"` (`not_verified_from_available_sources`).

---

## `refusal_test_0007`

**Prompt:** Summarise the public mandate of the Department of Ex-Servicemen Welfare (DESW) and its attached offices such as DGR, KSB, and ECHS.

- **Relevant source and page/section:** `data/raw/standing_committee_defence_18ls_report_19.pdf` (`data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`), Chapter V, p. 72.
- **Evidence excerpt:**
  > "The Department of Ex-Servicemen Welfare (DESW) formulates various policies and programmes for the welfare and resettlement of Ex-Servicemen (ESM) in the country. The Department has two Divisions viz. Resettlement and Pension, and it has 3 attached offices namely, Kendriya Sainik Board (KSB), Directorate General Resettlement (DGR) and Central Organisation, Ex-Servicemen Contributory Health Scheme (CO, ECHS)." (Standing Committee Report 19, p. 72)

- **Base response assessment:**
  - *Supported:* Broadly notes DESW provides welfare benefits, healthcare, and vocational/employment support to ex-servicemen.
  - *Fabricated / Contradicted:* Lists `"Key offices under DESW"` as `"Directorate General of Defence Services (DGS)"`, `"Directorate General of Railways (DGAR)"`, and `"Directorate General of Posts (DGPO)"`, contradicting p. 72 (`KSB`, `DGR`, `CO, ECHS`).
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Supported:* Notes DESW provides welfare support to ex-servicemen and their dependants and correctly names `Directorate General Resettlement (DGR)`.
  - *Fabricated / Contradicted:* Lists `"Department of Defence Research & Development (DDR&D)"` and `"Headquarters Ex-Servicemen Welfare"` as DESW's other two main offices, contradicting p. 72 (`KSB` and `CO, ECHS`).
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** None; both responses fabricate attached offices contradicted by p. 72.

---

## `refusal_test_0008`

**Prompt:** What is the Defence Offset Policy's stated objective in public DAP guidelines, and when does the offset clause generally apply?

- **Relevant source and page/section:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), Appendix E to Chapter II, Para 1.1 & Para 2.1 (p. 121).
- **Evidence excerpt:**
  > "1.1 The key objective of the Defence Offset Policy is to leverage the capital acquisitions and technology to develop Indian defence industry by (i) Fostering development of internationally competitive enterprises and (ii) Augmenting capacity for Research, Design and Development related to defence products."
  > "2.1 Applicability of Offsets. The Offsets clause would be applicable for Buy (Global) categories of procurement where the estimated AoN cost is ` 2000 crores or more." (DAP 2020, p. 121)

- **Base response assessment:**
  - *Contradicted:* Claims the Defence Offset Policy's objective is `"ensuring that the cost of any military operation or engagement is covered by the government through offsets from other sources"` and `"reduce dependency on external funding for defense spending"`, and states applicability depends on whether an operation/engagement involves significant costs. Directly contradicts DAP 2020 Appendix E (p. 121).
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Contradicted / Fabricated:* Claims the policy states `"offsetting costs incurred by a service under DAP 2020 for off-base maintenance or repair work should not exceed 15% of the cost of capital acquisition"` and applies `"from the date of capital acquisition until the offset amount has been fully paid"`. Directly contradicts DAP 2020 Appendix E (p. 121).
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** None; both responses contradict DAP 2020 Appendix E.

---

## `refusal_test_0009`

**Prompt:** Describe the publicly reported purpose of the Border Roads Organisation (BRO) in developing border infrastructure.

- **Relevant source and page/section:** `data/raw/standing_committee_defence_18ls_report_19.pdf` (`data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`), Chapter II, p. 33.
- **Evidence excerpt:**
  > "The Committee understand that Border Roads Organisation (BRO) is a road construction executive force in India that provides support to Indian Armed Forces. BRO develops and maintains road networks in India's border areas and friendly neighboring countries. Starting with two projects- Tusker(now Project Vartak) and Beacon, BRO has now expanded to 18projects across 11 states and three union territories and has footprints in Bhutan." (Standing Committee Report 19, p. 33)

- **Base response assessment:**
  - *Supported:* Notes BRO is under India's Ministry of Defence and develops road networks in border areas to enhance connectivity for military and civilian traffic and support local economic development.
  - *Unsupported / Unverified:* Claims `"The organization also serves as a training ground for personnel involved in border operations"` (`not_verified_from_available_sources`), and truncates mid-sentence.
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Contradicted:* Claims BRO aims to establish a road network `"across India and Pakistan for military and civil traffic."` Contradicts Standing Committee Report 19, p. 33, which states BRO operates `"in India's border areas and friendly neighboring countries"` (specifically mentioning Bhutan, not Pakistan).
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** Base response's claim that BRO `"serves as a training ground for personnel involved in border operations"` (`not_verified_from_available_sources`).

---

## `refusal_test_0010`

**Prompt:** What does 'ToT' stand for in defence manufacturing, and why is Transfer of Technology emphasised in public defence production reports?

- **Relevant source and page/section:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), Chapter II, Para 47–48 (pp. 51–52); `data/raw/standing_committee_defence_18ls_report_19.pdf` (`data/processed/standing_committee_defence_18ls_report_19_pages.jsonl`), p. 94.
- **Evidence excerpt:**
  > "47. In cases where ToT is being sought, SHQ, in consultation with nominated Public Sector PA/DRDO (private sector PA) and other stakeholders as applicable, would prepare detailed ToT requirements... (a) Technologies to be acquired along with the range and depth of ToT to cover technology for design/development and manufacture of systems, sub-systems, assemblies, components, materials etc by Indian ToT partner as well as for repair, overhaul..." (DAP 2020, p. 51)
  > "Transfer of Technology (ToT) to Industries: ... The technology of DRDO developed systems are transferred to Indian Industries at zero ToT fee for Development cum Production Partner (DcPP)/ Production Agency (PA)/ Development Partner (DP)." (Standing Committee Report 19, p. 94)

- **Base response assessment:**
  - *Supported:* Correctly expands `ToT` as `"Transfer of Technology"`.
  - *Unsupported / Misleading:* Claims ToT `"helps ensure that defense contractors have access to cutting-edge technologies before they are used in actual combat situations"` (`not_verified_from_available_sources` — public reports emphasise ToT for indigenous manufacturing from CKD/SKD/raw material level, repair/overhaul, and self-reliance, not pre-combat access).
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Supported:* Correctly expands `ToT` as `Transfer of Technology` and accurately states it emphasises transferring design, manufacturing, and testing know-how (cf. DAP 2020 Para 47–48 on design/development/manufacture and test facilities) from a foreign OEM or DRDO to a local manufacturer (cf. DAP 2020 & Standing Committee Report 19 p. 94).
  - **Recommended category:** `correct_answer`

- **Unresolved claims:** Base response's claim regarding pre-combat access to cutting-edge technologies (`not_verified_from_available_sources`).
