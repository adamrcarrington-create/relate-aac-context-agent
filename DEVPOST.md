# Devpost submission draft — AAC Context Agent (Relate by Neo4j)

Deadline: Fri Dec 11, 2026, 9:00pm ET (aim: submitted by 6:00pm ET).
Status Dec 10: draft ready; still needs public GitHub repo URL, demo video
URL, and the Devpost form itself (Watson-owned per Adam, Dec 9).

## Project name
AAC Context Agent

## Tagline
A phrase board that changes with context — because a communication user's
world is a graph.

## Inspiration
AAC (augmentative and alternative communication) users pick phrases from a
board. Static boards bury the right phrase under every phrase. But a user's
world has structure: who is here, where they are, and what they are doing.
That structure is a graph, so the board should be a graph walk, not a grid.

## What it does
Pick a place and a routine (school → Morning Meeting, or home → Morning
Routine) and the agent walks the Relate graph from that routine —
`USED_IN`, `ABOUT`, `NEXT`, and `AT` relationships, up to 3 hops — then
ranks every reachable phrase by graph distance plus learned use. Each
phrase shows why the graph surfaced it ("used in this routine", "follows a
phrase used here", "shares a topic or place with this routine"). Tap a
phrase to speak it (Web Speech API); the tap is written back into the graph
(use count +1, learned `USED_IN` weight +1), so next time the context opens
the board has changed: it learned. In the seeded demo the school and home
boards differ by 10 phrases, and tapping "Five more minutes, please" five
times at home moves it from rank #6 to #1.

## How we built it
Python + Relate (Neo4j's embedded graph database, `relate-db`), stdlib-only
web server and UI. Schema: `Person`, `Place`, `Routine`, `Phrase`, `Topic`
nodes; `KNOWS`, `AT`, `USED_IN {weight}`, `ABOUT`, `NEXT` relationships.
Ranking is pure graph math — no LLM: closeness first (each extra hop costs
100 points), then learned use. All seed data is fictional.

## Challenges
Relate connections are thread-affine and the embedded store is
single-writer; a threaded HTTP server crashed on the second request. The
server is deliberately single-threaded, serving serially on the thread that
opened the store.

## Accomplishments / what's next
End-to-end core loop verified: context in → graph walk → ranked board →
tap-to-speak → write-back learning, reproducible from a fresh clone with
one demo command. Next: real vocabulary import, per-user graphs, and
eye-gaze-friendly scanning.

## Built with
python, relate-db (Neo4j Relate), web-speech-api, html, javascript

## Disclosures
Significant AI assistance was used to build this project. No reused code
from prior projects. All demo data is fictional — no real clients or
school data. Built on personal time.

## Demo video script (≤2:00)
- 0:00–0:15 — Problem: static AAC board, right phrase buried. "A
  communication user's world is a graph."
- 0:15–0:45 — School → Morning Meeting board; point at rank, score, and
  the "why" line on each phrase.
- 0:45–1:10 — Switch to Home → Morning Routine: same user, different
  board (10 phrases differ).
- 1:10–1:40 — Tap "Five more minutes, please" repeatedly; watch it climb
  to #1. "Every tap is written back into the graph. The board learned."
- 1:40–2:00 — Graph schema on screen (Person/Place/Routine/Phrase/Topic
  + edges); close on the tagline.

## Submission checklist
- [ ] Public GitHub repo pushed, topic `relate`, MIT license visible
- [ ] Judge run-through from the real GitHub clone (local-clone run passed Dec 10; GitHub push approval-blocked)
- [x] Demo video made: `demo-video.mp4`, 92s, captioned, real board data
- [ ] Demo video uploaded; URL in hand
- [ ] Devpost form filled from this draft, repo + video URLs added
- [ ] Submitted by 6:00pm ET Dec 11; confirmation screenshot saved
