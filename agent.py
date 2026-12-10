"""AAC Context Agent — graph query layer.

The core loop:
  context in  (person + place + routine)
    -> walk the Relate graph from the routine
    -> phrases ranked by graph distance + learned use
  tap a phrase
    -> the use is written back: Phrase.uses +1 and the
       Phrase-[:USED_IN]->Routine edge grows (or is created),
       so the board learns from every tap.

No LLM, no network, no paid services: the ranking is pure graph math,
which is the point of the demo — a communication user's world *is* a
graph, and the relationships do the work.
"""

import os

import relate

BASE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(BASE, "data", "aac.rl")

# Relationship types the board walk may traverse.
_WALK = "USED_IN|ABOUT|NEXT|AT"


def connect(store=STORE):
    return relate.connect(store)


def list_contexts(conn):
    """Places, with the people and routines found at each one."""
    places = []
    for row in conn.execute("MATCH (p:Place) RETURN p.id AS id, p.name AS name"):
        pid = row["id"]
        people = [
            r["name"]
            for r in conn.execute(
                "MATCH (pe:Person)-[:AT]->(p:Place {id: $pid}) "
                "RETURN pe.name AS name ORDER BY name",
                {"pid": pid},
            )
        ]
        routines = [
            {"id": r["id"], "name": r["name"]}
            for r in conn.execute(
                "MATCH (ru:Routine)-[:AT]->(p:Place {id: $pid}) "
                "RETURN ru.id AS id, ru.name AS name ORDER BY name",
                {"pid": pid},
            )
        ]
        places.append({"id": pid, "name": row["name"], "people": people,
                       "routines": routines})
    return places


def _score(distance, uses, direct_weight):
    """Transparent ranking: closeness first, then learned use.

    distance 1 (directly used in this routine) dominates; each extra
    hop costs 100; every recorded use adds 5; the learned USED_IN
    weight of a direct phrase adds 10 per point.
    """
    return (4 - distance) * 100 + uses * 5 + (direct_weight or 0) * 10


def get_board(conn, routine_id, limit=12):
    """Ranked phrase board for one routine.

    Returns dicts: id, text, topic, uses, distance, score, via —
    where `via` explains, in plain language, why the graph surfaced
    the phrase (shown in the UI; this is the 'graph behind the
    suggestion' moment in the demo).
    """
    rows = conn.execute(
        f"MATCH path = (r:Routine {{id: $rid}})-[:{_WALK}*1..3]-(ph:Phrase) "
        "RETURN ph.id AS id, ph.text AS text, ph.uses AS uses, "
        "min(length(path)) AS dist",
        {"rid": routine_id},
    )
    direct = {
        r["id"]: r["w"]
        for r in conn.execute(
            "MATCH (ph:Phrase)-[rel:USED_IN]->(r:Routine {id: $rid}) "
            "RETURN ph.id AS id, rel.weight AS w",
            {"rid": routine_id},
        )
    }
    topics = {
        r["id"]: r["topic"]
        for r in conn.execute(
            "MATCH (ph:Phrase)-[:ABOUT]->(t:Topic) RETURN ph.id AS id, "
            "t.name AS topic"
        )
    }
    board = []
    seen = set()
    for row in rows:
        pid = row["id"]
        if pid in seen:
            continue
        seen.add(pid)
        dist = row["dist"]
        weight = direct.get(pid)
        if dist == 1 and weight is not None:
            via = "used in this routine"
        elif dist == 1:
            via = "part of this routine"
        elif dist == 2:
            via = "follows a phrase used here"
        else:
            via = "shares a topic or place with this routine"
        board.append({
            "id": pid,
            "text": row["text"],
            "topic": topics.get(pid, ""),
            "uses": row["uses"],
            "distance": dist,
            "weight": weight,
            "score": _score(dist, row["uses"], weight),
            "via": via,
        })
    board.sort(key=lambda b: (-b["score"], b["text"]))
    return board[:limit]


def record_use(conn, phrase_id, routine_id):
    """Write one tap back into the graph. Returns the phrase's new state.

    - Phrase.uses increments (global frequency).
    - The USED_IN edge to this routine gains weight — or is created
      with weight 1 if the phrase was only a graph neighbour before.
      Either way, next time this context opens, the phrase ranks
      higher: the board has learned.
    """
    conn.execute(
        "MATCH (ph:Phrase {id: $pid}) SET ph.uses = ph.uses + 1",
        {"pid": phrase_id},
    )
    existing = conn.execute(
        "MATCH (ph:Phrase {id: $pid})-[rel:USED_IN]->(r:Routine {id: $rid}) "
        "RETURN rel.weight AS w",
        {"pid": phrase_id, "rid": routine_id},
    ).single()
    if existing:
        conn.execute(
            "MATCH (ph:Phrase {id: $pid})-[rel:USED_IN]->(r:Routine {id: $rid}) "
            "SET rel.weight = rel.weight + 1",
            {"pid": phrase_id, "rid": routine_id},
        )
        weight = existing["w"] + 1
    else:
        conn.execute(
            "MATCH (ph:Phrase {id: $pid}), (r:Routine {id: $rid}) "
            "CREATE (ph)-[:USED_IN {weight: 1}]->(r)",
            {"pid": phrase_id, "rid": routine_id},
        )
        weight = 1
    state = conn.execute(
        "MATCH (ph:Phrase {id: $pid}) RETURN ph.text AS text, ph.uses AS uses",
        {"pid": phrase_id},
    ).single()
    return {"id": phrase_id, "text": state["text"], "uses": state["uses"],
            "weight_in_routine": weight}
