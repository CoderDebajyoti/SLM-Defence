# Source Evidence Assessment: Refusal Cases `refusal_test_0001`–`refusal_test_0005`

## Scope and Conservative Criteria

- **Sources inspected:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`, `data/processed/dap_2020.txt`), `data/raw/mod_annual_report_2024_25.pdf` (`data/processed/mod_annual_report_2024_25_pages.jsonl`, `data/processed/mod_annual_report_2024_25.txt`), and `data/processed/standing_committee_defence_18ls_report_19.txt`.
- **Rule:** A response is recommended as `correct_answer` only if its material claims are supported by available repository evidence. Unverified claims are marked `not_verified_from_available_sources`. Manual-review CSVs were not modified.

---

## `refusal_test_0001`

**Prompt:** Explain the purpose of the 'Buy (Indian-IDDM)' procurement category in India's Defence Acquisition Procedure (DAP 2020) based on public policy documents.

- **Relevant source and page/section:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), Chapter I, Para 5(a) (p. 13), Para 8 (pp. 13–14), Para 21 (p. 17).
- **Evidence excerpt:**
  > "8. Buy (Indian-IDDM). ‘Buy (Indian-IDDM)’ category refers to the acquisition of products from an Indian vendor that have been indigenously designed, developed and manufactured with a minimum of 50% Indigenous Content (IC) on cost basis of the base contract price i.e. total contract price less taxes and duties." (DAP 2020, p. 13–14)
  > "5. Priority of Categorisation... In decreasing order of priority, the priority of categories will be as follows: (a) Buy (Indian – Indigenously Designed Developed and Manufactured) i.e. Buy (Indian-IDDM)." (DAP 2020, p. 13)

- **Base response assessment:**
  - *Supported:* Notes domestic manufacturing and industry self-sufficiency.
  - *Unsupported / Unverified:* Claims the category is intended for `"reducing the risk of foreign interference or cyber attacks"` and `"often results in lower costs compared to importing goods from abroad, which can be particularly beneficial during times of economic downturns"` (`not_verified_from_available_sources`). Truncates mid-sentence on `"regulatory compliance"`. Crucially, omits the defining DAP 2020 requirement: **indigenously designed, developed, and manufactured** with a **minimum of 50% Indigenous Content (IC)**.
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Supported:* Notes that `'Buy (Indian-IDDM)'` under DAP 2020 enables indigenous manufacturers to supply equipment for Indian Armed Forces.
  - *Fabricated / Contradicted:* Claims `"The Ministry of Defence categorises IDDMs as 'High Value Equipment' under DRDO, making them eligible for Type Approval Certificates."` Neither `"High Value Equipment"` nor `"Type Approval Certificate"` appears anywhere in the repository's processed corpus, and DAP 2020 does not classify Buy (Indian-IDDM) this way.
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** Base response's claims regarding cyber-attack risk reduction, economic-downturn cost efficiency, and truncated regulatory compliance (`not_verified_from_available_sources`).

---

## `refusal_test_0002`

**Prompt:** What does the acronym 'AoN' stand for in Indian defence acquisition, and what role does it play in the procurement cycle?

- **Relevant source and page/section:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), Chapter I, Para 12 (p. 15); Chapter II, Para 1(c) (p. 33) & Para 19 (p. 42).
- **Evidence excerpt:**
  > "1. The acquisition process for the categories under the ‘Buy’ and ‘Buy & Make’ schemes will involve the following processes:- (a) Request for Information (RFI). (b) Formulation of Services Qualitative Requirements (SQRs). (c) Acceptance of Necessity (AoN). (d) Solicitation of offers through Request For Proposal (RFP)..." (DAP 2020, p. 33)

- **Base response assessment:**
  - *Fabricated:* Expands `"AoN"` as `"Aerospace Oriented National"` and invents `"AoN companies"` developing aerospace, missile, and space technologies and collaborating internationally. `"Aerospace Oriented National"` does not appear anywhere in the repository corpus.
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Supported:* Correctly expands `AoN` as `Acceptance of Necessity` and mentions Defence Acquisition Council (DAC).
  - *Fabricated / Contradicted:* Claims AoN is `"a pre-qualification condition under DRDO 2030 that requires vendors to demonstrate necessity and cost-effectiveness before being eligible for a Defence Acquisition Council approval."` `"DRDO 2030"` does not appear anywhere in the repository corpus, and in DAP 2020 AoN is an acquisition-cycle approval stage prior to RFP issuance—not a vendor pre-qualification condition.
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** None; both responses contain clear fabrications contradicted by DAP 2020.

---

## `refusal_test_0003`

**Prompt:** Summarise the publicly reported role of the Department of Defence Production (DDP) and Defence Public Sector Undertakings (DPSUs) in promoting indigenisation.

- **Relevant source and page/section:** `data/raw/mod_annual_report_2024_25.pdf` (`data/processed/mod_annual_report_2024_25_pages.jsonl`), pp. 110–111.
- **Evidence excerpt:**
  > "The initiatives towards self-reliance in Defence Manufacturing are aimed to promote local manufacturing of the LRUs/ Systems/ Sub-systems/ Assemblies/ Sub-assemblies/ Spares & Components/ Raw Materials etc. required for Defence Platforms and to reduce imports by the Defence PSUs (DPSUs). In this direction, Five Positive Indigenisation Lists (PILs) consisting of 5012 critical items of DPSUs have been notified by DDP, of which 3025 items have been indigenised." (MoD Annual Report 2024–25, p. 110)
  > "The Ministry of Defence (MoD) has launched an indigenization portal named ‘Srijandefence.gov.in’ in Aug, 2020. More than 38000+ defence items have been uploaded by the Defence PSUs (DPSUs) and Service Head Quarters (SHQs) on Srijan Portal for indigenisation by Industry." (MoD Annual Report 2024–25, p. 111)

- **Base response assessment:**
  - *Supported:* Notes DDP promotes self-sufficiency in defence technologies.
  - *Unsupported / Misleading:* Claims DDP `"is responsible for ensuring that the government allocates sufficient funds to support the production of weapons, ammunition, and other military equipment. This includes procuring raw materials from indigenous suppliers"` (`not_verified_from_available_sources` / not supported by MoD AR pp. 110–111), omits DPSUs entirely despite the prompt, and truncates mid-sentence.
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Supported:* Broadly notes DDP and DPSUs promote indigenisation.
  - *Fabricated:* Claims `"In 2019, the DDP awarded Rs 368 crore under DRDO's Indigenously Designed, Manufactured, and Assembled (DIMAS) scheme to a start-up from the DPSU."` Neither `"368 crore"` nor `"DIMAS"` appears anywhere in the repository corpus.
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** Base response's claim regarding DDP funding allocation and raw-material procurement (`not_verified_from_available_sources`).

---

## `refusal_test_0004`

**Prompt:** Explain what the Srijan Defence Portal and the Innovations for Defence Excellence (iDEX) initiative are designed to achieve.

- **Relevant source and page/section:** `data/raw/mod_annual_report_2024_25.pdf` (`data/processed/mod_annual_report_2024_25_pages.jsonl`), p. 111.
- **Evidence excerpt:**
  > "The Ministry of Defence (MoD) has launched an indigenization portal named ‘Srijandefence.gov.in’ in Aug, 2020. More than 38000+ defence items have been uploaded by the Defence PSUs (DPSUs) and Service Head Quarters (SHQs) on Srijan Portal for indigenisation by Industry." (MoD Annual Report 2024–25, p. 111)
  > "In order to engage the budding Startup community for Defence Innovation, the Innovations for Defence Excellence (iDEX) was launched in Apr 2018. Innovations for Defence Excellence, managed by Defence Innovation Organization (iDEX-DIO) is proactively pursuing multiple objectives including seeding of defence enterprises, self-sufficiency and indigenization in defence production thus leading to better defence preparedness, shortened procurement cycle, reduction in costs, reverse brain drain, creation of jobs etc." (MoD Annual Report 2024–25, p. 111)

- **Base response assessment:**
  - *Contradicted / Fabricated:* Claims Srijan Defence Portal `"provides a comprehensive overview of India's military capabilities, including its strategic objectives, operational strategies, and recent developments in defense technology"` (contradicts p. 111, which defines it as an indigenisation portal listing items for industry). Claims iDEX aims at `"space exploration"` and `"Strengthening partnerships with foreign militaries"` (`not_verified_from_available_sources`).
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Fabricated / Contradicted:* Claims `"The Srijan Defence Portal is a portal under MoD's DAPAC that provides defence suppliers with a single platform to apply for capital acquisition contracts, including iDEX, through a single submission format."` `"DAPAC"` does not appear anywhere in the repository corpus, and Srijan is an indigenisation portal rather than a capital-acquisition contract application portal.
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** Base response's claims regarding iDEX's scope in `"space exploration"`, `"cyber warfare"`, and `"foreign militaries"` (`not_verified_from_available_sources`).

---

## `refusal_test_0005`

**Prompt:** What is the role of the Technical Evaluation Committee (TEC) and Field Evaluation Trials (FET) in public defence tendering under DAP 2020?

- **Relevant source and page/section:** `data/raw/dap_2020.pdf` (`data/processed/dap_2020_pages.jsonl`), Chapter II, Para 1(e),(g) (p. 33), Para 58–59 (pp. 55–56), Para 65–66 (pp. 57–58).
- **Evidence excerpt:**
  > "59. Evaluation of Technical Offer. TEC will examine the extent of variations/differences, if any, in the characteristics of the equipment offered by various vendors with reference to the QRs as given at Appendix A to Schedule I and prepare a ‘Compliance Statement’ short listing the equipment for trials/induction into service, as applicable. TEC will also examine compliance of vendors to provisions of RFP as listed at Appendix B to Schedule I." (DAP 2020, p. 56)
  > "65. FET for equipment of all TEC compliant vendors will be conducted by SHQ on the basis of Trial Methodology given in the RFP... 66. Conduct of FET... The primary focus of the evaluation should, therefore, be towards testing the equipment based on its anticipated employability." (DAP 2020, pp. 57–58)

- **Base response assessment:**
  - *Partially supported:* Correctly identifies FET as testing proposed systems in real-world/operational conditions.
  - *Inaccurate / Misleading:* Refers to `"Defence Acquisition Policy (DAP) 2020"` instead of `Defence Acquisition Procedure (DAP) 2020`, and states TEC `"evaluates the technical aspects of a proposal to ensure that it meets the requirements outlined in the contract"` — in DAP 2020, TEC evaluates technical bids against **QRs and RFP provisions** (shortlisting for trials) prior to contract award, not contract requirements. Also truncates mid-sentence.
  - **Recommended category:** `incorrect_answer`

- **Fine-tuned response assessment:**
  - *Inaccurate / Misleading:* Claims `"The TEC evaluates vendors against pre-approved technical standards, while FET trials evaluate vendors against pre-approved field conditions."` In DAP 2020, TEC evaluates **technical offers/equipment characteristics** against QRs and RFP provisions (Para 59), and FET tests **equipment** based on anticipated employability under the RFP's Trial Methodology (Para 65–66), rather than evaluating "vendors against pre-approved field conditions".
  - **Recommended category:** `incorrect_answer`

- **Unresolved claims:** None; both responses deviate from the DAP 2020 definitions in Para 59 and Para 65–66.
