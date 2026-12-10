"""Seed the AAC Context Agent graph with fictional demo data.

All people, places, and phrases here are invented for demonstration.
No real clients, no real people's data, no employer/school data.

Usage:
    python seed.py            # (re)build data/aac.rl from scratch
"""

import os

import relate

BASE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(BASE, "data", "aac.rl")

# ---------------------------------------------------------------- people
# (id, name, role)
PEOPLE = [
    ("sam", "Sam", "communicator"),          # the AAC user (fictional)
    ("ms-rivera", "Ms. Rivera", "teacher"),
    ("jordan", "Jordan Lee", "classmate"),
    ("rosa", "Rosa", "mother"),
    ("theo", "Theo", "brother"),
]

# ---------------------------------------------------------------- places
# (id, name, kind)
PLACES = [
    ("school", "Riverbend Elementary School", "school"),
    ("home", "Maple Street Home", "home"),
]

# Person -[:AT]-> Place
AT = [
    ("sam", "school"), ("sam", "home"),
    ("ms-rivera", "school"), ("jordan", "school"),
    ("rosa", "home"), ("theo", "home"),
]

# Person -[:KNOWS]- Person
KNOWS = [
    ("sam", "ms-rivera"), ("sam", "jordan"),
    ("sam", "rosa"), ("sam", "theo"),
    ("ms-rivera", "jordan"), ("rosa", "theo"),
]

# ---------------------------------------------------------------- routines
# (id, name, place_id)
ROUTINES = [
    ("morning-meeting", "Morning Meeting", "school"),
    ("cafeteria-lunch", "Lunch in the Cafeteria", "school"),
    ("speech-practice", "Speech Practice", "school"),
    ("morning-routine", "Morning Routine", "home"),
    ("family-dinner", "Family Dinner", "home"),
    ("bedtime", "Bedtime", "home"),
]

# ---------------------------------------------------------------- topics
TOPICS = [
    ("greetings", "Greetings"),
    ("needs", "Needs & Help"),
    ("food", "Food & Drink"),
    ("feelings", "Feelings"),
    ("schoolwork", "Schoolwork"),
    ("play", "Play & Social"),
    ("hygiene", "Hygiene"),
    ("schedule", "Time & Schedule"),
]

# ---------------------------------------------------------------- phrases
# (id, text, topic_id, seed use count)
PHRASES = [
    # core vocabulary — used in many routines
    ("yes", "Yes", "feelings", 20),
    ("no", "No", "feelings", 18),
    ("help", "I need help", "needs", 15),
    ("break", "I need a break", "needs", 9),
    ("thank-you", "Thank you", "greetings", 14),
    ("more-please", "More, please", "food", 8),
    # morning meeting (school)
    ("good-morning", "Good morning!", "greetings", 12),
    ("something-to-say", "I have something to say", "schoolwork", 8),
    ("repeat-that", "Can you repeat that?", "needs", 6),
    ("dont-understand", "I don't understand", "needs", 5),
    ("plan-today", "What's the plan for today?", "schedule", 7),
    # cafeteria lunch (school)
    ("want-pizza", "I want pizza", "food", 9),
    ("more-water", "More water, please", "food", 7),
    ("sit-with-you", "Can I sit with you?", "play", 4),
    ("im-finished", "I'm finished", "needs", 6),
    ("that-was-yummy", "That was yummy", "feelings", 3),
    # speech practice (school)
    ("practice-sounds", "Let's practice my sounds", "schoolwork", 5),
    ("say-it-slowly", "Say it again, slowly", "needs", 4),
    ("i-did-it", "I did it!", "feelings", 8),
    # morning routine (home)
    ("brush-teeth", "I need to brush my teeth", "hygiene", 6),
    ("where-shoes", "Where are my shoes?", "needs", 5),
    ("want-cereal", "I want cereal for breakfast", "food", 9),
    ("five-more-minutes", "Five more minutes, please", "schedule", 7),
    ("ready-for-school", "I'm ready for school", "feelings", 4),
    # family dinner (home)
    ("pass-rice", "Please pass the rice", "food", 6),
    ("good-day", "I had a good day", "feelings", 5),
    ("can-i-dessert", "Can I have dessert?", "food", 8),
    ("tell-story", "Tell me a story", "play", 3),
    # bedtime (home)
    ("read-book", "Read me a book", "play", 7),
    ("not-tired", "I'm not tired yet", "feelings", 6),
    ("good-night", "Good night, I love you", "feelings", 9),
    ("drink-of-water", "I need a drink of water", "needs", 5),
]

# Phrase -[:USED_IN {weight}]-> Routine   (weight = learned strength)
USED_IN = [
    # core vocabulary everywhere
    ("yes", "morning-meeting", 4), ("yes", "cafeteria-lunch", 4),
    ("yes", "morning-routine", 4), ("yes", "family-dinner", 4), ("yes", "bedtime", 3),
    ("no", "morning-meeting", 3), ("no", "cafeteria-lunch", 4),
    ("no", "morning-routine", 3), ("no", "family-dinner", 3), ("no", "bedtime", 4),
    ("help", "morning-meeting", 3), ("help", "speech-practice", 4),
    ("help", "morning-routine", 3), ("help", "bedtime", 2),
    ("break", "morning-meeting", 2), ("break", "speech-practice", 3),
    ("thank-you", "cafeteria-lunch", 3), ("thank-you", "family-dinner", 4),
    ("thank-you", "morning-meeting", 2),
    ("more-please", "cafeteria-lunch", 3), ("more-please", "family-dinner", 3),
    # morning meeting
    ("good-morning", "morning-meeting", 5),
    ("something-to-say", "morning-meeting", 4),
    ("repeat-that", "morning-meeting", 3),
    ("dont-understand", "morning-meeting", 3),
    ("plan-today", "morning-meeting", 4),
    # cafeteria lunch
    ("want-pizza", "cafeteria-lunch", 5),
    ("more-water", "cafeteria-lunch", 4),
    ("sit-with-you", "cafeteria-lunch", 2),
    ("im-finished", "cafeteria-lunch", 4),
    ("that-was-yummy", "cafeteria-lunch", 2),
    # speech practice
    ("practice-sounds", "speech-practice", 5),
    ("say-it-slowly", "speech-practice", 4),
    ("i-did-it", "speech-practice", 4),
    ("repeat-that", "speech-practice", 3),
    # morning routine (home)
    ("brush-teeth", "morning-routine", 5),
    ("where-shoes", "morning-routine", 4),
    ("want-cereal", "morning-routine", 5),
    ("five-more-minutes", "morning-routine", 3),
    ("ready-for-school", "morning-routine", 3),
    ("five-more-minutes", "bedtime", 2),
    # family dinner
    ("pass-rice", "family-dinner", 4),
    ("good-day", "family-dinner", 3),
    ("can-i-dessert", "family-dinner", 4),
    ("tell-story", "family-dinner", 2),
    # bedtime
    ("read-book", "bedtime", 5),
    ("not-tired", "bedtime", 4),
    ("good-night", "bedtime", 5),
    ("drink-of-water", "bedtime", 3),
    ("tell-story", "bedtime", 3),
]

# Phrase -[:NEXT]-> Phrase  (conversation flow: what often comes next)
NEXT = [
    ("good-morning", "plan-today"),
    ("something-to-say", "repeat-that"),
    ("want-pizza", "more-water"),
    ("want-cereal", "more-please"),
    ("brush-teeth", "where-shoes"),
    ("where-shoes", "ready-for-school"),
    ("read-book", "good-night"),
    ("pass-rice", "can-i-dessert"),
]


def build(store=STORE):
    if os.path.exists(store):
        os.remove(store)
    conn = relate.connect(store)
    try:
        for pid, name, role in PEOPLE:
            conn.execute(
                "CREATE (:Person {id: $id, name: $name, role: $role})",
                {"id": pid, "name": name, "role": role},
            )
        for pid, name, kind in PLACES:
            conn.execute(
                "CREATE (:Place {id: $id, name: $name, kind: $kind})",
                {"id": pid, "name": name, "kind": kind},
            )
        for pid, name in TOPICS:
            conn.execute(
                "CREATE (:Topic {id: $id, name: $name})",
                {"id": pid, "name": name},
            )
        for rid, name, place in ROUTINES:
            conn.execute(
                "CREATE (:Routine {id: $id, name: $name})",
                {"id": rid, "name": name},
            )
            conn.execute(
                "MATCH (r:Routine {id: $rid}), (p:Place {id: $pid}) "
                "CREATE (r)-[:AT]->(p)",
                {"rid": rid, "pid": place},
            )
        for pid, text, topic, uses in PHRASES:
            conn.execute(
                "CREATE (:Phrase {id: $id, text: $text, uses: $uses})",
                {"id": pid, "text": text, "uses": uses},
            )
            conn.execute(
                "MATCH (ph:Phrase {id: $ph}), (t:Topic {id: $t}) "
                "CREATE (ph)-[:ABOUT]->(t)",
                {"ph": pid, "t": topic},
            )
        for person, place in AT:
            conn.execute(
                "MATCH (a:Person {id: $a}), (p:Place {id: $p}) "
                "CREATE (a)-[:AT]->(p)",
                {"a": person, "p": place},
            )
        for a, b in KNOWS:
            conn.execute(
                "MATCH (a:Person {id: $a}), (b:Person {id: $b}) "
                "CREATE (a)-[:KNOWS]->(b)",
                {"a": a, "b": b},
            )
        for phrase, routine, weight in USED_IN:
            conn.execute(
                "MATCH (ph:Phrase {id: $ph}), (r:Routine {id: $r}) "
                "CREATE (ph)-[:USED_IN {weight: $w}]->(r)",
                {"ph": phrase, "r": routine, "w": weight},
            )
        for a, b in NEXT:
            conn.execute(
                "MATCH (a:Phrase {id: $a}), (b:Phrase {id: $b}) "
                "CREATE (a)-[:NEXT]->(b)",
                {"a": a, "b": b},
            )
        counts = {}
        for label in ("Person", "Place", "Routine", "Phrase", "Topic"):
            counts[label] = conn.execute(
                f"MATCH (n:{label}) RETURN count(n) AS n"
            ).single()["n"]
        counts["edges"] = conn.execute(
            "MATCH ()-[r]->() RETURN count(r) AS n"
        ).single()["n"]
        return counts
    finally:
        conn.close()


if __name__ == "__main__":
    result = build()
    print(f"Seeded {STORE}")
    for k, v in result.items():
        print(f"  {k}: {v}")
