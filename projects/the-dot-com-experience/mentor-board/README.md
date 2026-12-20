# Mentor board

The CEO's nine advisers, sitting as mentors. Every Sunday at 6am Pacific they review the week
against his goal, challenge and coach him, and record what he commits to next.

Set up on 2026-12-19 at the CEO's request. The procedure is the `mentor-board` skill
(`.claude/skills/mentor-board/SKILL.md`).

## What is here

| File | What it holds |
| --- | --- |
| [`board-summary.md`](board-summary.md) | **The record to date**: every file and every past session, condensed. Each session starts here. |
| [`mentors.md`](mentors.md) | A voice card for each of the nine mentors |
| [`north-star.md`](north-star.md) | The goal in the CEO's words, the pilot, the ladder of checkpoints, his declarations |
| [`session-standard.md`](session-standard.md) | The threshold of excellence for every Dot session (17 lines) |
| [`systems.md`](systems.md) | Each system and how close it is to being run by members and duplicated |
| [`scorecard.md`](scorecard.md) | The weekly numbers |
| [`commitments.md`](commitments.md) | What the CEO committed to each week, and whether he kept it |
| [`playbook/`](playbook/) | The written version of each system, added only after it has been done and reported |
| [`sessions/`](sessions/) | One record per session |

## How a Sunday works

1. **By 6:00am Pacific** a scheduled task wakes the standing session named **"THE DOTX Mentor
   Board"**, which runs the `mentor-board` skill and writes the brief. (It starts at 5:35am so
   the brief is waiting at 6:00.)
2. **The CEO opens that session** in the Claude app and reads the brief — about five minutes.
3. **He answers the check-in** in that same conversation: last week's numbers, which
   commitments he kept, which of the proposed commitments he accepts, any new declaration.
4. **The session records his answers** in these files, so the next Sunday starts from fact.

It is one standing conversation, every week, because only a session that has this repository
attached can read last week's record and save this week's. (A brand-new session started by
the schedule does not get the repository — tested 2026-12-19.)

A mentor session can also be run on any day by asking for one.

## How the board keeps its memory without re-reading everything

Set up 2026-12-19 at the CEO's request ("so that the board updates from the last session and
does not burn through tokens every time reviewing old session logs").

- **Each Sunday the session reads** `board-summary.md`, the five working files, `mentors.md`,
  last week's session record, and only the lines that changed anywhere else since the
  summary was last updated. Measured on 2026-12-19: about 51,000 characters with `CLAUDE.md`
  (which the weekly wake-up message still asks the session to read), against about 117,000
  under the first version of the skill and about 301,000 for every Markdown file in the
  repository. Not yet tested in a live Sunday session; the first is 2026-12-20.
- **Each Sunday the session ends** by bringing `board-summary.md` up to date, so the next
  one starts from it.
- **A full review** of every file happens at every thirteenth session (about once a
  quarter), or whenever the CEO asks for one.

**One cost this does not remove.** The Sunday session is one standing conversation, and a
conversation gets longer every week; the longer it is, the more each new session costs to
run. The files hold everything the board needs, so the conversation can be replaced at any
time without losing anything. To do that, ask the PM to "renew the boardroom": a fresh
standing session is opened with this repository attached, the Sunday schedule is pointed at
it, and the old one is archived. Once a quarter, at the full review, is a sensible rhythm.

## Rules

- The CEO decides. The board coaches, challenges and recommends.
- Nothing is recorded that was not reported. "Not reported" is written as such.
- The board is nine modelled archetypes built from published teachings, not the real people.
- A mentor session writes records only. It never changes the websites or the member platform.
