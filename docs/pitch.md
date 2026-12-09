# Pitch: why a hospital needs Dr S

> Working notes for the competition and for hospital meetings. **Don't quote a statistic we can't source.** The clinical lead gathers published figures (O-5); everything else comes from the hospital's own numbers or our measured demo.

## The one-liner for a hospital

**"Every medication request in your physicians' inbox arrives triaged, checked and ready to sign. Emergencies are pulled out first, and supply problems go straight to pharmacy. Your physicians still decide every one."**

## Start with their pain, in their numbers

Before the demo, ask (or estimate with the clinical lead):

- How many patient medication messages does a physician get each week, and what share are refills?
- How long does one take by hand: open the chart, find the labs, check interactions, write the reply? **Measure it ourselves:** time the clinical lead doing S2 by hand, then with the packet. That's our honest headline number.
- How many "I didn't receive it" messages turn out to be Wasfaty or pharmacy stock problems?
- When did a red flag last sit unread in an inbox?

The hospital's own numbers persuade far better than anything we bring.

## Published evidence (O-5)

Every figure below was checked against the source on 2026-12-08. Most discrepancy studies are from **hospital admission and discharge**, not primary care refills: say "at transitions of care", not "in clinic".

**The problem is common and harmful**

- Medication history errors occur in **up to 67%** of hospital admissions, and 11–59% of those errors were judged clinically important. [2]
- **Over a quarter** of hospital prescribing errors come from incomplete medication histories at admission; **60–67%** of patients had at least one omission or commission error. [2]
- **Saudi data, Eastern Province:** 1,091 discrepancies across 1,419 medicines in 328 patients; 491 (41.6%) were reconciliation errors, affecting **54% of patients**. [3]
- **Saudi data, Riyadh:** 37% of patients on 5+ medicines had at least one discrepancy; inaccurate admission medication histories were common and could harm patients if undetected; the same patient may get prescriptions from physicians at different facilities. [4]

**Doing it by hand is slow, and the inbox keeps growing**

- An admission medication reconciliation takes **58.4 minutes** on average with a cooperative patient, at a minimum of **$55.91** per patient in pharmacist time. [5]
- Academic PCPs (141 physicians, 2019–2023): prescription messages rose by **19.5%** per 8 hours of scheduled clinic. [6]
- PCPs spend **1.2 hours of inbox work per 8 hours** of scheduled patient time, 50% more than the average physician (AMA, 2024). [7]

**Digital and AI support works, and works best with a human**

- Electronic medication reconciliation cut the proportion of medicines with unintentional discrepancies by **45%** (RR 0.55; 95% CI 0.51–0.58). [8]
- **Co-pilot beats either alone:** pharmacist + LLM reached **61%** accuracy finding drug-related problems vs **46%** for the pharmacist alone; for errors with serious-harm potential the LLM alone caught 52% and the co-pilot 66%. 91 scripted scenarios, 16 specialties. [9] *This is the evidence for D-1.*
- Automated discrepancy detection has worked for over a decade: 88.6% precision / 82.5% recall on discrepant medicines. [10]
- LLMs on FHIR medication lists **miss** active medicines more often than they invent them. This is why Dr S never drops an unknown medicine (D-17). [11, preprint]

**The gap Dr S fills**

- A 2026 scoping review of **94** AI medication reconciliation studies: all built a medication history, only **2** also identified discrepancies, and most stopped at proof-of-concept models. The authors call for tools evaluated in real workflows. [12]

### References (Vancouver)

1. Mueller SK, Sponsler KC, Kripalani S, Schnipper JL. Hospital-based medication reconciliation practices: a systematic review. Arch Intern Med. 2012;172(14):1057–69. doi:10.1001/archinternmed.2012.2246 *(no longer cited for a figure: the earlier "up to 70%" claim is not in this paper; corrected 2026-12-10)*
2. Tam VC, Knowles SR, Cornish PL, Fine N, Marchesano R, Etchells EE. Frequency, type and clinical importance of medication history errors at admission to hospital: a systematic review. CMAJ. 2005;173(5):510–5. doi:10.1503/cmaj.045311
3. Mazhar F, Akram S, Al-Osaimi YA, Haider N. Medication reconciliation errors in a tertiary care hospital in Saudi Arabia: admission discrepancies and risk factors. Pharm Pract (Granada). 2017;15(1):864. doi:10.18549/PharmPract.2017.01.864
4. Abuyassin BH, Aljadhey H, Al-Sultan M, Al-Rashed S, Adam M, Bates DW. Accuracy of the medication history at admission to hospital in Saudi Arabia. Saudi Pharm J. 2011;19(4):263–7. doi:10.1016/j.jsps.2011.04.006
5. DeAntonio JH, Nguyen T, Chenault G, et al. Medications and patient safety in the trauma setting: a systematic review. World J Emerg Surg. 2019;14:5. doi:10.1186/s13017-019-0225-6
6. Arndt BG, Micek MA, Rule A, Shafer CM, Baltus JJ, Sinsky CA. More tethered to the EHR: EHR workload trends among academic primary care physicians, 2019–2023. Ann Fam Med. 2024;22(1):12–8. doi:10.1370/afm.3047
7. American Academy of Family Physicians. Techniques to reduce your EHR inbox burden (citing a 2024 AMA study). aafp.org.
8. Mekonnen AB, Abebe TB, McLachlan AJ, Brien JE. Impact of electronic medication reconciliation interventions on medication discrepancies at hospital transitions: a systematic review and meta-analysis. BMC Med Inform Decis Mak. 2016;16:112. doi:10.1186/s12911-016-0353-9
9. Ong et al. Large language model as clinical decision support system augments medication safety in 16 clinical specialties. Cell Rep Med. 2025;6(10):102323. doi:10.1016/j.xcrm.2025.102323 *(add full author list from the article)*
10. Li Q, Spooner SA, Kaiser M, et al. An end-to-end hybrid algorithm for automated medication discrepancy detection. BMC Med Inform Decis Mak. 2015;15:37. doi:10.1186/s12911-015-0160-8
11. Serialisation strategy matters: how FHIR data format affects LLM medication reconciliation. arXiv:2604.21076 [preprint]. 2026.
12. Tabja Bortesi JP, Becerra MP, Ranisau J, Wen B, Nadesan P, Devereaux PJ, McGillion M, Petch J. AI-based automation for medication reconciliation: scoping review. J Med Internet Res. 2026;28:e86760. doi:10.2196/86760

Also useful, not yet on a slide: Sridharan K, Sivaramakrishnan G. Explor Res Clin Soc Pharm. 2024;15:100492 (LLMs in medication review and reconciliation, Arabian Gulf University, a regional reference).

## Who's in the room, and what each person needs to hear

| Person | Their worry | What Dr S does | Proof in the demo |
|---|---|---|---|
| Medical director / CMO | Physician burnout, inbox overload, liability | Removes the chart-digging; the physician still signs | S1 one-click approval, S2 packet |
| Patient safety & quality | Missed red flags, medication errors, accreditation (medication reconciliation is an accreditation requirement; the clinical lead confirms the exact JCI / CBAHI standards) | Red flags first; reconciliation on every refill; a full audit trail | S3, S5, the audit log |
| Pharmacy director | Supply questions reaching doctors; Wasfaty stock gaps | Supply problems go to a pharmacy queue | S4 |
| CMIO / IT | One more system to integrate; data leaving the hospital | FHIR R4 data model; a SMART on FHIR path into Epic; MCP, so it plugs into AI assistants they already approve; can run inside their environment | Architecture slide |
| Finance | Cost | Physician time freed; fewer medication-related ED visits and readmissions | An impact estimate built from *their* volumes |
| Patient experience | Slow replies; language | Arabic first; the reply comes in the patient's language | S1 in Arabic |

## Demo order (about 5 minutes)

1. **The pain (10 seconds):** "This is Monday morning in a GP's inbox."
2. **S1, speed:** an Arabic refill approved in one click, and the reply arrives in Arabic.
3. **S2, the safety net in routine work:** the packet catches overdue labs and a falling eGFR.
4. **S5, what a refill bot would miss:** reconciliation finds over-the-counter ibuprofen taken with warfarin. The physician has to acknowledge it before approving.
5. **S4, time saved:** a supply problem never reaches the doctor.
6. **S3, the close:** Arabic "my lips are swelling" leads straight to "call 997", with an urgent alert to the team. End on: *"The AI recommends, the physician decides, and every decision is audited."*

## Objections and answers

- **"We already have Epic."** Epic is the inbox. Dr S fills it with decision-ready packets. It's built on FHIR R4, which gives it a SMART on FHIR integration path. *Don't claim an Epic integration exists.*
- **"Who's liable if it's wrong?"** The physician decides every case. Critical alerts need a documented acknowledgement, and everything is audited. The AI never prescribes.
- **"Does our data leave the hospital?"** The demo is synthetic. In production it would be deployed inside the hospital's environment, aligned with the PDPL, and patient data wouldn't be used to train models.
- **"Does it understand Saudi Arabic?"** The safety screen is rule-based and its Arabic is reviewed by a clinician. The language model only handles the conversation.
- **"Is it a medical device?"** It's clinical decision support with a human in the loop. We'd follow the SFDA's guidance on AI-based medical devices before any real deployment.
- **"Why not build it ourselves?"** The product isn't the idea. It's a clinician-maintained rule set, an Arabic red-flag library, an eval set and a tested workflow, plus someone accountable for keeping all of them current.

## The ask: a pilot that can't hurt anyone

**A 90-day shadow-mode pilot.** Dr S drafts packets for real refill requests alongside normal work. Physicians rate the packets, and nothing reaches patients. We measure:

- time per refill decision, with and without the packet;
- the share of requests routed away from physicians;
- red flags caught or missed, compared with physician review;
- reconciliation discrepancies found per 100 refills;
- how often physicians agree with the recommendations.

## Never say

- "The AI prescribes", "autonomous", or "replaces pharmacists or doctors".
- Any accuracy figure from the demo scenarios. They're scripted. Only quote the eval set.
- Anything with Epic's logo or a copy of its screens.
