# IP notes: can we stop a hospital copying this?

> Research notes from 2026-12-06. **Not legal advice.** Confirm with a Saudi patent agent before acting.

## Short answer

- **The idea itself is very unlikely to be patentable**, and in practice a patent wouldn't stop a hospital building something similar.
- **Protect the project with agreements, secrecy and speed** (below).
- **If you still want a patent, file before any public demo,** including the competition.

## What Saudi patent law excludes (SAIP)

- Discoveries, scientific theories and mathematical methods.
- Schemes, rules and methods of doing business, and purely mental acts.
- Methods of diagnosing or treating the human body. Products used in those methods *can* be patented.
- Computer programs "as such". Code is protected by copyright instead. Computer-related inventions with a technical effect may be patentable.

"An AI triages refill requests and a doctor approves them" reads as a business or medical method. A narrow, technical method might qualify, but only a patent agent can judge that.

## The timing trap

- Public disclosure before you file destroys novelty.
- The exceptions are narrow:
  - showing the invention at an *officially recognised international exhibition* in the 12 months before filing;
  - disclosure *through abuse* in the 6 months before filing.
- A competition demo probably doesn't count as either.
- Sources disagree on whether Saudi law has any wider grace period, so **assume it has none.**
- Ask the agent about getting a priority date cheaply before the demo. One route is a provisional filing in another Paris Convention country, which gives you 12 months to decide on SAIP or PCT filings.

## What actually protects you (do these this week)

1. **A founders' agreement between the two of you:**
   - who owns the IP;
   - the equity split;
   - what happens if one of you leaves.

   This is a bigger real risk than a hospital copying you. Also check whether the clinical lead's **university IP policy** claims work done using university resources.
2. **Read the competition's terms.** Some competitions take rights to, or a licence over, what's submitted.
3. **Keep the moat private.** The rules, eval set, scenarios, prompts and code stay in the private repo. Demos show the product, not the internals.
4. **Use a mutual NDA before any detailed meeting with a hospital.** If they won't sign one for a first meeting, show only the demo.
5. **Register the name as a trademark** with SAIP. It's cheap and quick.
6. **Git history is a dated record** of who wrote what, and when.
7. **Move fast.** Hospitals buy from vendors who maintain the product, support it and carry the compliance work (SFDA, PDPL, NCA cybersecurity controls). A copied build comes with none of that.

## Who to talk to

- A Saudi-registered patent agent or attorney.
- The clinical lead's university innovation or tech-transfer office, which is often free.
- SAIP: https://www.saip.gov.sa

## Sources

- WIPO, Saudi Arabia responses on patent exceptions: https://www.wipo.org/export/sites/www/scp/en/exceptions/replies/saudi_arabia.pdf
- WIPO SCP comments (novelty and exhibition exception): https://www.wipo.org/export/sites/www/scp/en/meetings/session_23/comments_received/saudi_arabia.pdf
- Mondaq, "Protecting patentable technology" (software in KSA): https://webiis05.mondaq.com/saudiarabia/patent/382668/protecting-patentable-technology
- IP Coster, Saudi Arabia patent guide (grace-period exceptions): https://ip-coster.com/IPGuides/patent-saudi-arabia
- UK Government, "IP in Saudi Arabia" (says there is no grace period, which conflicts with the sources above): https://www.gov.uk/guidance/ip-in-saudi-arabia
