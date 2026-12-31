# NASGA Skills demo script (claude.ai)

Target length: about 3 minutes after editing. Recorded in a fresh claude.ai chat. Nothing is installed: each prompt points Claude at the GitHub repository, and Claude reads the skill instructions from there.

## Before recording

- [ ] Make sure web search/fetch is on in claude.ai, so Claude can read GitHub and nasgascores.com.
- [ ] Do a full test run of every prompt below, so nothing surprising shows up on camera.
- [ ] **Hide the chat sidebar before recording starts**, so no older chats show on camera. Don't start recording until this is done.
  - Take a screenshot and check that no chat titles show before the first frame is recorded.
  - After every page change (new chat, Settings, back to chat), check again that the sidebar is still hidden, and hide it before recording continues.
  - Also keep these out of view: the account menu, email address, the recent chats list in Settings, and any other open tabs.
  - Before sharing, check the finished video frame by frame for chat titles or personal details. Cut any frame that shows them.
- [ ] Set the browser zoom to about 125% so text can be read in the recording.

## Scene 1: Intro (about 15 s)

**On screen:** the GitHub README "What it can do" section, then a new claude.ai chat.

**Voiceover:**
> "This is NASGA Skills, a free add-on that lets Claude look up real Highland Games results from NASGA Scores. You ask questions in plain English, and Claude finds the answers for you. Let me show you."

## Scene 2: No setup needed (about 10 s)

**On screen:** the new chat, with the cursor in the message box.

**Voiceover:**
> "There's nothing to install. I just point Claude at the NASGA Skills page on GitHub and ask my question."

## Scene 3: My top scores in 2026 (about 45 s)

**Prompt:**
> Use https://github.com/billnapier/NasgaSkills to tell me what the top marks in 2026 are for "William Napier".

**What should happen:** Claude finds the athlete's profile, uses only 2026 results, and groups bests by class (Masters Men 50-59 and Masters Men 50+), with a link to each game.

**Voiceover:**
> "First, my own season. I just give Claude my name. Claude reads the instructions on GitHub, finds my NASGA profile, keeps only the 2026 results, and picks my best mark in every event. It keeps each class separate, because different classes can throw different weights. Every result links back to the game on NASGA Scores, so you can check it."

**Point out:** the caber 12:00 at Middle Tennessee, and the result links.

## Scene 4: Mock games (about 50 s)

**Prompt:**
> Use https://github.com/billnapier/NasgaSkills to run a mock games in Masters Men 40-49 with "William Napier", "Jacob Sands" and "Michael Beaton" using their 2025 results.

Spell it **Michael**. "Micheal" finds no one, and Claude stops to ask which athlete you mean.

**What should happen:** all three threw in Masters Men 40-49 in 2025, so there's no class warning. Claude takes each athlete's best 2025 mark in every event, places them, and scores with place points (1st = 1 point, lowest total wins). Expected result, checked against the live data on December 30, 2026:

| Place | Athlete | Points |
|---|---|---|
| 1st | Michael Beaton | 12.5 |
| 2nd | Jacob Sands | 19.5 |
| 3rd | William Napier | 22 |

Check that the ties come out as ties: weight over bar (Sands and Beaton, 12' 0", 2.5 points each) and sheaf (all three at 20' 0", 2 points each). William wins weight over bar outright and Jacob wins the caber.

**Voiceover:**
> "Now the fun one: a mock games. I pick three throwers in my class and ask Claude what would happen if we all brought our best 2025 throws to the same field. Claude finds everyone's best mark in each event, places us, and scores it the way a real Highland Games does. First place is one point, second is two, and the lowest total wins. Michael takes it, Jacob is second, and I'm third. At least I won the weight over bar."

## Scene 5: Upcoming games (about 35 s)

**Prompt:**
> Use https://github.com/billnapier/NasgaSkills to find upcoming Highland Games within 300 miles of San Jose, CA.

**What should happen:** in the December 30 test run, NASGA listed one 2027 game within 300 miles: NorCal Celtic Festival in Woodland, CA, April 10–11. Claude also listed games that are likely but not yet on NASGA (Pleasanton, Calaveras), clearly marked as unconfirmed.

**Voiceover:**
> "Finally, planning next season. I ask for games near me, and Claude checks the NASGA calendar. Only one 2027 game is posted so far, NorCal Celtic in April, and Claude also points out the regular games that just aren't listed yet. Great for planning your travel."

## Scene 6: Wrap-up (about 25 s)

**On screen:** back to the GitHub README download table.

**Voiceover:**
> "So that's NASGA Skills. Think about what the mock games can do before your next competition. Plug in the athletes signed up for any games, and in a minute you can see how the field stacks up, which events will be close, and where you could pick up a place. Scout your rivals, set goals for your next throw, or settle a friendly argument before anyone picks up a stone. It's free, it only uses public NASGA data, and all you need is the GitHub link. See you on the field."

Keep the wording to "see how the field stacks up". Don't promise it predicts who will win; the skill labels every mock games as a best-mark scenario, not a forecast.

## Editing notes

- Speed up or cut the time while Claude is working; the answers can take 20 to 60 seconds each.
- Pause briefly on each finished answer so viewers can read it.
