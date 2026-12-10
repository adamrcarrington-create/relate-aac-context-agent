# AAC Context Agent

**A phrase board that changes with context — because a communication user's
world is a graph.**

AAC (augmentative and alternative communication) users pick phrases from a
board. Static boards bury the right phrase under every phrase. But a user's
world has structure: *who* is here, *where* they are, and *what* they are
doing. This agent models that world as a graph in **Relate** (Neo4j's
embedded graph database) and walks it: pick a context, and the phrases
connected to that context rise to the top. Tap a phrase to speak it — and
the tap is written back into the graph, so the board learns.

Built for the **Relate by Neo4j** hackathon (December 2026).

## The core loop

1. **Context in** — a place and a routine (e.g. *Riverbend Elementary
   School → Morning Meeting*, or *Maple Street Home → Morning Routine*).
2. **Graph walk** — from the `Routine` node, the agent traverses
   `USED_IN`, `ABOUT`, `NEXT`, and `AT` relationships up to 3 hops and
   collects every reachable `Phrase`.
3. **Ranking** — pure graph math, no LLM: closeness first (each extra hop
   costs 100 points), then learned use (each recorded use adds 5, each
   point of learned `USED_IN` weight adds 10). Every phrase shows *why*
   the graph surfaced it ("used in this routine", "follows a phrase used
   here", "shares a topic or place with this routine").
4. **Speak** — tap a phrase and the browser speaks it (Web Speech API).
5. **Write-back** — the tap increments `Phrase.uses` and strengthens the
   `Phrase-[:USED_IN]->Routine` edge (creating it if the phrase was only
   a graph neighbour). Next time the context opens, the board has changed:
   it learned.

## Graph schema

Nodes: `Person`, `Place`, `Routine`, `Phrase`, `Topic`

Relationships:

| Edge | Meaning |
| --- | --- |
| `Person -[:KNOWS]-> Person` | people in the user's world |
| `Person -[:AT]-> Place` | who is found where |
| `Routine -[:AT]-> Place` | where a routine happens |
| `Phrase -[:USED_IN {weight}]-> Routine` | phrase belongs to a routine; `weight` is learned |
| `Phrase -[:ABOUT]-> Topic` | what a phrase is about |
| `Phrase -[:NEXT]-> Phrase` | conversational flow — what often comes next |

## Quick start (judges)

Requires Python 3.10+.

```bash
git clone https://github.com/adamrcarrington-create/relate-aac-context-agent.git && cd relate-aac-context-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python seed.py     # build the seeded graph store at data/aac.rl
python demo.py     # one-command CLI demo of the whole core loop
python web/server.py   # web UI at http://127.0.0.1:8765
```

Run `python seed.py` once after `pip install` to build the seeded store
at `data/aac.rl`; then `demo.py` and the web UI run immediately. Note the demo and UI *write back* into the store (that is the
learning loop); run `python seed.py` any time to reset it to the pristine
seed.

In the web UI: switch between **Morning Meeting** at school and **Morning
Routine** at home and watch the board change; tap "Five more minutes,
please" a few times at home and watch it climb.

## Files

| File | What it is |
| --- | --- |
| `seed.py` | Fictional seed data + graph builder |
| `agent.py` | The query layer: contexts, graph-walk ranking, write-back |
| `demo.py` | CLI end-to-end demo (both contexts + learning check) |
| `web/server.py` | Stdlib-only web server + JSON API |
| `web/index.html` | Phrase-board UI with tap-to-speak |
| `data/aac.rl` | The seeded Relate store, built by `seed.py` (inspect it with any Relate client) |

## Why a graph?

Because the relationships *are* the feature. "I want cereal for breakfast"
matters at home in the morning and is noise in a school meeting — no
keyword search knows that, but a two-hop walk does. And when a phrase is
used somewhere new, one new `USED_IN` edge teaches the board permanently.
The graph is also inspectable: every suggestion carries its reason, which
matters for a tool a speech-language pathologist configures for a real
communicator.

## Disclosures

- **AI use:** This project was built with significant AI assistance
  (an AI agent fleet) under the direction of Adam Carrington, a
  speech-language pathologist who designed the concept, schema, and
  ranking approach and reviewed the result.
- **Reused code:** None. All code is new for this hackathon.
- **Data:** All seed data is fictional — invented people, places, and
  phrases. No real client data, no employer data, nothing confidential.
- **Context:** Built on the author's own time, unrelated to his employer.
- **Dependencies:** `relate-db` (Relate, by Neo4j) and the Python standard
  library. No paid services, no API keys, no LLM required.

## License

MIT — see `LICENSE`.
