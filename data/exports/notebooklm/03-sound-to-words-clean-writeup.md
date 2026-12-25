# Why a 90%-Accurate Transcript Can Still Scramble a Medicine Name and Dose — 3-Minute Companion Brief

> **Lecture 3 of 8** · **Fundamental Limit:** Missing physical information

## 1. Plain-Language Takeaway
**Everyday puzzle:** Why can a speech-to-text tool transcribe normal sentences cleanly yet botch a rare person's name or medicine dose?

Spoken words have no silent spaces between them, and neighboring sounds physically reshape each other. To untangle that stream, a recognizer leans on common word patterns it learned during training. That context guess fixes ordinary sentences, yet it can overwrite an unfamiliar name or dose with a common dictionary word. If speakers paused cleanly after every single word and only used a tiny fixed vocabulary, context guessing would barely be needed.

## 2. Five-Step First-Principles Breakdown
1. **What changed:** Modern recognizers score whole sequences of learned sound units and context together, allowing flexible word boundaries instead of rigid dictionary cuts.
2. **Why it helps:** Flexible boundaries handle blended sounds, fast casual speech, and new accents without snapping every mumbled clip to a wrong dictionary entry.
3. **Why that matters:** Spoken audio carries no visible spaces between words, and fast articulation alters vowels and consonants. Rigid cut-and-match rules lose critical information on everyday conversation.
4. **Real situation:** A doctor dictates "Give 15 milligrams of Metformin" while speaking quickly in a clinic hallway. The recognizer hears one continuous wave where the end of "fifteen" blends into "milligrams," so it relies on word patterns plus a clinic drug list to choose the right spelling instead of substituting a common word.
5. **What would disprove it:** Cut conversational recordings at fixed silent gaps and match each chunk to a fixed pronunciation table. If that matches joint sequence decoding on real talk, flexible alignment is unnecessary.

## 3. Real-Case Limit
- **What this one case shows:** A fast clinic dictation shows how blended sounds and rare drug names force a recognizer to balance audio clues against context hints.
- **What this one case does not cover:** Dictating a clear medical order does not show overlapping speakers, children's developing speech, or clinical cases where keeping filler words ("um," "uh") matters more than polishing grammar.

## 4. Active-Recall Transfer Check
- **Scenario:** Two clinic dictation tools both score 10% word error on a hospital test. Tool A drops "um" and "uh"; Tool B swaps drug names and doses. Why does word error fail to separate them?
- **Strong answer:** Word error counts every edit equally, so harmless filler drops and dangerous drug-name swaps produce the exact same 10% score.
- **Common misconception:** Treating both dictation tools as equally safe because their headline word-error score is identical.
