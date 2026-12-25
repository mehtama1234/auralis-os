# Why High Accuracy Still Misses Medicine Names

*Two transcripts can earn the exact same `10%` overall word-error score — one drops two harmless filler words, while the other scrambles the drug name and the dose.*

## The Big Question

Why does a speech-to-text system with a `90%` or `95%` average accuracy score still mangle rare medicine names, street addresses, and account numbers when it matters most?

## Plain Answer

**Everyday words:** `average`, `filler`, `name`, `dose`, `guess`, `list`

Every overall word-error score treats every word in a sentence as equally important: dropping "um" or "the" counts the exact same penalty as turning "metoprolol fifty milligrams" into "metro pole fifteen milligrams." Because everyday words appear millions of times in training recordings while rare drug names and surnames appear only a few times, a speech recognizer plays the odds and replaces an unfamiliar sound with the closest common phrase it knows. Passing a headline average score therefore says almost nothing about whether the critical facts survived.

**When the answer changes:** When a doctor or caller only speaks common everyday vocabulary with no rare names, codes, or numbers, the overall word-error score closely tracks real usefulness.

## Why It Works — Five Steps Down

### 1. Why This Happens (What Changed)
Modern speech recognizers predict whole word sequences using strong language habits learned from huge text collections. That habit repairs mumbled everyday grammar cleanly, yet pushes the recognizer to "autocorrect" rare names and unfamiliar medical terms into common English words.

### 2. Why It Is Hard (Immediate Cause)
Continuous speech has no blank spaces between words in the raw sound wave. To decide where one word ends and the next begins, the recognizer balances acoustic evidence against how often a word appears in its training data. A rare medicine name has almost no prior frequency weight, so even slight room noise lets a common look-alike phrase win.

### 3. Why the Obvious Shortcut Fails (Fundamental Limit: `information`)
The obvious shortcut is to celebrate a low overall word-error score (`10%` or `5%`) across a general benchmark and ship the system to clinics or call centers. In our repeatable local test on a 20-word medical instruction, two transcripts both score an identical `10.0%` overall word-error rate (`2` edits out of `20` words). Case A drops two filler words and has `0.0%` critical-fact error. Case B scrambles the drug name and dose — `100.0%` critical-fact failure — while showing the exact same `10.0%` headline score.

### 4. What Actually Fixes the Root Cause (Real Situation)
Clinics, pharmacies, and customer-support desks fix this in two steps. First, they grade critical words — drug names, dosages, patient surnames, and account numbers — on a separate scoreboard that cannot be diluted by common words like "please" and "the." Second, they supply the active context list (such as the clinic's formulary or the caller's open order) directly into the recognizer's decoding step so rare valid terms get fair acoustic weight.

### 5. What Simple Check Would Show This Is Wrong (Disproof Test)
This explanation would be wrong if two transcripts with the same overall word-error score always carried the same clinical or business risk, or if lowering overall word error on everyday news clips automatically eliminated drug-name substitutions without context lists or separate entity grading.

## Real Everyday Case

**What actually happens:** A clinician dictates a 20-word discharge note: *"Please give the patient metformin five hundred milligrams twice daily with meals and schedule a follow-up visit next Tuesday."* If the recognizer drops "Please" and "a", the note is completely safe. If it keeps every filler word right but turns "metformin five hundred" into "met for men five", the average word-error score is identical, yet the prescription is dangerously wrong.

**What this single case does not cover:** Spoken dictation of a single clear note does not test live back-and-forth interruptions or overlapping speakers, which are governed by turn-taking timing in the next chapter.

## Check Your Understanding

- **Scenario:** Two speech vendors compete for a pharmacy phone line. Vendor A reports `8%` overall word error and `18%` drug-name error. Vendor B reports `10%` overall word error and `2%` drug-name error.
- **Question:** Which vendor is safer for the pharmacy, and why did the overall word-error score point in the wrong direction?
- **Strong Answer:** Vendor B is far safer because it makes nine times fewer mistakes on the drug names that control patient safety; the overall score favored Vendor A only because common filler words outnumber drug names in every sentence and dilute the average.
- **Partial Answer:** Pick Vendor B because drug names matter more than filler words, without explaining how word frequency dilutes the pooled average.
- **Common Misconception:** Picking Vendor A because `8%` is always safer than `10%`.

## Key Real-World Numbers

- **`10.0%` overall word error, `0.0%` critical-fact error:** Dropping `2` harmless filler words in a `20`-word medical sentence leaves the order completely intact.
- **`10.0%` overall word error, `100.0%` critical-fact error:** Scrambling the drug name and dose (`2` edits in `20` words) produces the exact same headline score while failing every critical fact.
