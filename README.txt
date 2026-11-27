THE LAPSE CATCHER — free giveaway from "Build It With AI" (Episode 32)

Licenses, med cards, permits, registrations, policies — everything your business stands on
expires on its own schedule, and a spreadsheet does not interrupt your week to say so. This
tool reads a one-paste roster and shows every lapse, every renewal window, and the days of
lapsed coverage you are carrying — against an audit date you declare.

WHAT'S IN THIS FOLDER
- Lapse_Catcher.html ....... the tool. One file. Open it in any browser. No internet, no
                             account, nothing you paste leaves your machine.
- sample/roster.csv ........ the episode's sample paste (Kestrel Courier & Freight — fictional)
- PROMPTS.txt .............. the exact three prompts from the episode, word for word
- checker.py ............... the independent second implementation (Python) used to verify the
                             tool — run: python3 checker.py roster.csv
- lapse_v1_FIRST_BUILD_NOT_THE_TOOL.js ... the first build, kept verbatim, bugs and all
                             (no renewal handling; swallows slash dates; rolls June 31st)
- lapse_v2_SECOND_BUILD_NOT_THE_TOOL.js .. the second build, kept verbatim (stops short of the
                             renew-now line; first-row-wins renewals; 28-day February;
                             lapses-today counted dead)

HOW TO USE IT ON YOUR OWN ROSTER
1. Open Lapse_Catcher.html. Click "Try the sample business" to see it work.
2. List your credentials in a CSV with columns (then drop the file on the page, or paste it):
   Holder, Credential, Expires   (Expires as YYYY-MM-DD, e.g. 2027-03-14)
   Renewed a card? Add the new row and leave the old one — the page supersedes it for you.
3. Set the audit date (it defaults to today), your renew-now window, watch window, and any
   grace days your jurisdiction honestly allows.
4. Read the tiles. Lapsed and renew-now first; the 90-day calendar is your planning list.
   The page refuses what it cannot read and says why, out loud.

HONEST LIMITS
- It does not know your state's or city's rules. A grace period is yours to declare, never
  its to assume.
- It reads one date per credential. Photographing the card is your phone's job; typing its
  date takes less time than finding it.
- It will not remind you by email — it is a page, not a service. Open it Monday mornings, or
  whenever you pay bills. (Paid products like Expiration Reminder exist exactly for the
  reminder half; this page is the audit half, free.)
- The sample company is fictional. Any resemblance is coincidence.

Found a bug? Ask the AI to fix it — and make it prove the fix on the dates, the way the
episode does, not with reassurance.
