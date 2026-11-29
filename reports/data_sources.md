# Data Source Register

Public data sources designated for the **SLM-Defence** assignment:
- **Task 1:** Context-aware acronym and terminology expansion for Indian defence procurement and policy documents.
- **Task 2:** Factual summarisation of public defence policy documents without introducing unsupported information.

| Source name | Official website/source URL | Intended use | Download date | Licence or terms of use | Downloaded status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Defence Acquisition Procedure (DAP) 2020 — Ministry of Defence | https://www.ddpmod.gov.in/sites/default/files/2024-02/dap-2020-11-nov-21_0_0.pdf | Both (Task 1 & Task 2) | 2026-11-29 | To be verified | Downloaded | Saved to `data/raw/dap_2020.pdf` (7,150,522 bytes; 691 pages). Verified title: "DEFENCE ACQUISITION PROCEDURE 2020" (PDF metadata title: `DAP VOL 1 - FINAL 14 DEC 20.pdf`). |
| Ministry of Defence Annual Reports | https://www.ddpmod.gov.in/sites/default/files/f8e94bda5b77b0d965c38149f88e92d60cd38ff431611165edca1c59b99653ff/4fd1090a4871149c4845f914894dca251728a192696dcf1d284a02fb51618c3d.pdf | Both (Task 1 & Task 2) | 2026-11-29 | To be verified | Downloaded | Source portal: Department of Defence Production, Ministry of Defence. Saved to `data/raw/mod_annual_report_2024_25.pdf` (11,538,049 bytes; 282 pages). Confirmed "ANNUAL REPORT 2024-25" and Ministry of Defence, Government of India. |
| Press Information Bureau (PIB) releases — Ministry of Defence | https://pib.gov.in/AllRelease.aspx | Both (Task 1 & Task 2) | 2026-11-29 | To be verified | Downloaded (10 releases) | Collected 10 English Ministry of Defence releases in `data/raw/pib/` (PRIDs `2331418`–`2343412`; see PIB Collection Register below). |
| DRDO public press releases and technology pages | https://www.drdo.gov.in/ | Both (Task 1 & Task 2) | 2026-11-29 | To be verified | Downloaded (5 pages) | Collected 5 English-language DRDO institutional and scheme overview pages as clean UTF-8 text in `data/raw/drdo/` (see DRDO Collection Register below). |
| Standing Committee on Defence reports — Lok Sabha | https://sansad.in/getFile/app/lsscommittee/Defence/18_Defence_19.pdf?source=app | Both (Task 1 & Task 2) | 2026-11-29 | To be verified | Downloaded | Standing Committee on Defence (2025-26), Eighteenth Lok Sabha — Nineteenth Report: "Demands for Grants (2026-27): General Defence Budget, Border Roads Organisation, Indian Coast Guard, Defence Estates Organization, Welfare of Ex-Servicemen and DRDO (Demand Nos. 19, 20 and 21)" (presented 18.03.2026 / March 2026). Saved to `data/raw/standing_committee_defence_18ls_report_19.pdf` (3,427,706 bytes; 151 pages). |

## PIB Collection Register (`data/raw/pib/`)

| # | Title | Publication date | Exact URL | Source ministry | Download date | Saved file |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Raksha Mantri addresses 15th Convocation of Defence Institute of Advanced Technology (DIAT), Pune | 29 NOV 2026 1:21PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2343412 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-29_diat_pune_15th_convocation.txt` |
| 2 | Phase-I of DHTI’s first international capacity-building programme for officers of Fiji’s Ministry of Defence & Veteran Affairs concludes at Suva | 28 NOV 2026 2:17PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2342998 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-28_dhti_fiji_capacity_building_phase1.txt` |
| 3 | DELIVERY OF VINDHYAGIRI DESIG (Y3024) (PROJECT 17A INDIGENOUS ADVANCED STEALTH FRIGATE) | 27 NOV 2026 6:04PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2342700 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-27_delivery_vindhyagiri_project17a_frigate.txt` |
| 4 | India and UAE agree to accelerate co-development & co-production of next generation defence equipment at 14th JDCC meeting in Abu Dhabi | 26 NOV 2026 8:00PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2342210 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-26_india_uae_14th_jdcc_defence_cooperation.txt` |
| 5 | Raksha Mantri addresses Convocation & Valedictory Ceremony of 66th NDC Course in New Delhi | 26 NOV 2026 2:56PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2341878 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-26_ndc_66th_course_convocation.txt` |
| 6 | Aero India 2027: Record exhibitor demand prompts major capacity expansion by Ministry of Defence | 25 NOV 2026 3:59PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2341213 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-25_aero_india_2027_capacity_expansion.txt` |
| 7 | MoD inks Rs 1,976.40 crore contract with Israel Aerospace Industries for upgradation & obsolescence management of Barak Point Defence Missile System for Indian Navy | 18 NOV 2026 5:46PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2338016 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-18_mod_iai_barak_upgradation_contract.txt` |
| 8 | Cabinet creates a pathway for all Agniveers to be absorbed in Defence Forces | 04 NOV 2026 4:14PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2332524 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-04_cabinet_agniveer_absorption_pathway.txt` |
| 9 | Raksha Mantri chairs meeting of Consultative Committee of Ministry of Defence on ‘Modernisation of Indian Defence Forces’ in Jaisalmer | 03 NOV 2026 1:08PM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2331955 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-03_consultative_committee_mod_modernisation.txt` |
| 10 | Aatmanirbhar Bharat: MoD inks Rs 53,866.50 crore contracts with GRSE & GSL for 8 Next Generation Corvettes for Indian Navy | 02 NOV 2026 11:53AM | https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2331418 | Ministry of Defence | 2026-11-29 | `data/raw/pib/2026-11-02_mod_grse_gsl_next_gen_corvettes_contracts.txt` |

## DRDO Collection Register (`data/raw/drdo/`)

| # | Title | Exact source URL | Publication date | Download date | Saved file |
| --- | --- | --- | --- | --- | --- |
| 1 | About DRDO | https://www.drdo.gov.in/drdo/en/organisation/about-drdo | Not available | 2026-11-29 | `data/raw/drdo/about_drdo_organisation_overview.txt` |
| 2 | Technology Clusters | https://www.drdo.gov.in/drdo/en/organisation/technology-cluster | Not available | 2026-11-29 | `data/raw/drdo/drdo_technology_clusters.txt` |
| 3 | Corporate Clusters | https://www.drdo.gov.in/drdo/en/organisation/corporate-clusters | Not available | 2026-11-29 | `data/raw/drdo/drdo_corporate_clusters.txt` |
| 4 | Certification Services | https://www.drdo.gov.in/drdo/en/offerings/schemes-and-services/certification-services | Not available | 2026-11-29 | `data/raw/drdo/drdo_certification_services.txt` |
| 5 | Startups Support | https://www.drdo.gov.in/drdo/en/offerings/schemes-and-services/startups-support | Not available | 2026-11-29 | `data/raw/drdo/drdo_startups_support_initiative.txt` |
