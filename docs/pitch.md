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
