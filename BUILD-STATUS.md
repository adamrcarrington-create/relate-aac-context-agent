# BUILD-STATUS — AAC Context Agent (Relate by Neo4j hackathon)

Last updated: Dec 10, 2026, ~11:00 EST (local git + video done; GitHub push approval-blocked)
Deadline: Fri Dec 11, 2026, 9:00pm ET (aim: submitted by 6:00pm ET)

## State: core loop built and verified end-to-end, locally

Everything below was run for real in this workspace; quoted output is
actual program output, not a claim. Local only — no GitHub repo created,
nothing pushed. Ownership update (Dec 9): Adam handed Relate fully to
Watson ("Relate is yours") — repo push, demo video, and Devpost submit are
Watson's, no Adam steps left.

## Dec 10 update (portfolio supervision run, ~05:00 EST)

- Re-verified in a throwaway copy (pristine store untouched): `demo.py`
  exit 0, boards differ by 10 phrases, learning check 365 → 440,
  rank #6 → #1 — identical to Dec 8 evidence.
- UI polish pass DONE (`web/index.html`): topic colour coding (all 8 seed
  topics mapped), rank + score badge per phrase, larger tap targets
  (min-height 104px), visible focus ring, reduced-motion support,
  aria-labels. Live-tested: `GET /` 200 (5,560 B), board API returns
  score/topic/via as the UI expects.
- `DEVPOST.md` written: full submission draft (inspiration, what it does,
  build, challenges, disclosures), ≤2-min video script, submission
  checklist.
- STILL OPEN, deadline-critical: public GitHub repo + push, judge
  run-through from the real clone, demo video, Devpost submit.

## What exists

| File | Contents |
| --- | --- |
| `seed.py` | Fictional seed data + builder. 5 People, 2 Places, 6 Routines, 32 Phrases, 8 Topics, 108 edges. Schema: Person/Place/Routine/Phrase/Topic; KNOWS, AT, USED_IN {weight}, ABOUT, NEXT. All names invented (Sam, Ms. Rivera, Jordan Lee, Rosa, Theo; "Riverbend Elementary School", "Maple Street Home"). No real clients, no Gray/school data. |
| `agent.py` | Query layer: `list_contexts`, `get_board` (variable-length graph walk over USED_IN/ABOUT/NEXT/AT, ranked by distance + use frequency + learned weight, each phrase carries a plain-language "via" reason), `record_use` (write-back: `uses` +1, USED_IN weight +1 or edge created). |
| `demo.py` | One-command CLI demo: both contexts, board diff, learning check. |
| `web/server.py` | Stdlib-only HTTP server + JSON API (`/api/contexts`, `/api/board`, `/api/use`). Single-threaded deliberately — a Relate connection is thread-affine and the store is single-writer (found live, see below). |
| `web/index.html` | Phrase-board UI: place/routine pickers, who-is-here line, big tap targets, Web Speech API tap-to-speak, board re-renders re-ranked after every tap. |
| `data/aac.rl` | Pre-seeded Relate store, pristine (re-seeded after testing), committed-ready. |
| `README.md` | Judge-facing: concept, schema, quick start, disclosures (significant AI use, no reused code, fictional data, own-time). |
| `LICENSE` | MIT. |
| `requirements.txt` | `relate-db>=1.6` (only dependency; rest is stdlib). |

## Verified — evidence

Seed (real output):

```
Seeded .../data/aac.rl
  Person: 5
  Place: 2
  Routine: 6
  Phrase: 32
  Topic: 8
  edges: 108
```

Core loop via `python demo.py` (real output, abridged):

- School board (Morning Meeting) top: `Yes [440]`, `No [420]`,
  `Good morning! [410]`, `I need help [405]`, `Thank you [390]`,
  `I have something to say [380]`, `What's the plan for today? [375]`…
- Home board (Morning Routine) top: `Yes [440]`, `No [420]`,
  `I need help [405]`, `I want cereal for breakfast [395]`,
  `I need to brush my teeth [380]`, `Five more minutes, please [365]`,
  `Where are my shoes? [365]`…
- **"Boards differ: 10 phrases appear on one board but not the other."**
- NEXT traversal visible: `More, please` reaches the home board at
  distance 2 ("follows a phrase used here") via
  `I want cereal for breakfast -[:NEXT]-> More, please`.
- Learning check (real output): tapping "Five more minutes, please" 5× →
  `write-back: uses now 12, USED_IN weight now 8` → phrase moved
  **rank #6 → #1 (score 365 → 440)**. "The board learned."

Web server (real output from live HTTP calls against the running server):

```
GET / -> 200, 4678 bytes
CTX Riverbend Elementary School | people: ['Jordan Lee', 'Ms. Rivera', 'Sam'] | routines: ['Lunch in the Cafeteria', 'Morning Meeting', 'Speech Practice']
CTX Maple Street Home | people: ['Rosa', 'Sam', 'Theo'] | routines: ['Bedtime', 'Family Dinner', 'Morning Routine']
BOARD morning-meeting top3: ['Yes', 'No', 'Good morning!']
BOARD bedtime top3: ['No', 'Yes', 'Good night, I love you']
POST /api/use read-book@bedtime -> used: {'id': 'read-book', 'text': 'Read me a book', 'uses': 8, 'weight_in_routine': 6}
  bedtime top3 now: ['No', 'Yes', 'Read me a book']
```

Fresh-clone judge run-through: project copied to a clean directory,
fresh venv, `pip install -r requirements.txt` (relate-db 1.6.0),
`python demo.py` — reproduced identical results (boards differ by 10;
learning check 365 → 440, rank #6 → #1).

## Gotchas found live (fixed)

- Relate connections are **thread-affine** ("Relate connection used from
  a thread other than the one that opened it", DB-API threadsafety = 1).
  `ThreadingHTTPServer` crashed `/api/contexts`; server is now
  single-threaded `HTTPServer`, serving serially on the opening thread.
- The embedded store is **single-writer**: opening a second connection to
  the same store raises `storage locked`. One connection per process.
- After all testing, `data/aac.rl` was re-seeded pristine, so the shipped
  store matches the documented seed exactly.

## Blocked

Nothing.

## What's next

1. **GitHub repo + push** (public, topic `relate`, MIT) — Watson-owned
   since Dec 9; not yet done.
2. ~~UI polish pass~~ — DONE Dec 10 (see update above).
3. **Judge run-through #2** from the actual GitHub clone once pushed.
4. **Demo video** (≤2 min) — script in `DEVPOST.md`; Watson-owned.
5. **Devpost submit** — Fri Dec 11, aim 6:00pm ET; draft in `DEVPOST.md`.


## Dec 10 gate run (~11:00 EST)

- Local git initialized, commit `a5fa763` (12 files; `.venv`, `__pycache__`,
  binary `data/aac.rl`, and `*.mp4` gitignored — judges run `python seed.py`
  to build the store; README updated to say so).
- **GitHub repo creation BLOCKED on approval:** `create_repository`
  (public `relate-aac-context-agent`) was policy-denied — this run originated
  from proactive work, which cannot prompt for write approval. Needs Adam /
  main chat to approve the GitHub write, then push + set topic `relate`
  (no topic tool in the connector catalog).
- Judge run-through from a **local** clone of that commit (real GitHub clone
  still pending the push): fresh venv, `pip install -r requirements.txt`,
  `python seed.py`, `python demo.py` — exit 0, boards differ by 10,
  "Five more minutes, please" rank #6 → #1, score 365 → 440.
- **Demo video DONE:** `demo-video.mp4`, 92 seconds, 1280×720, captioned
  (silent), rendered from real board data pulled live from the app
  (school board, home board, 5 tap write-backs uses 8→12 / weight 4→8,
  schema close). Not a screen recording — no browser available in this run.
  Needs upload (YouTube/Vimeo) for a Devpost URL.
- **Devpost submit BLOCKED:** no browser/session available in this run;
  draft in `DEVPOST.md` is ready to paste once repo + video URLs exist.
