"""One-command end-to-end demo of the AAC Context Agent core loop.

    python demo.py

Seeds the store if needed, then:
  1. prints the two contexts (school morning meeting / home morning),
  2. prints the ranked phrase board for each — they differ, because
     the graph around each routine differs,
  3. taps a low-ranked phrase several times and re-prints its board
     to show the write-back: the board learns.
"""

import os

import agent
import seed


def show_board(conn, routine_id, title):
    board = agent.get_board(conn, routine_id)
    print(f"\n=== {title} ===")
    for i, item in enumerate(board, 1):
        print(f"{i:2}. [{item['score']:>4}] {item['text']:<32} "
              f"topic={item['topic']:<16} uses={item['uses']:<3} "
              f"dist={item['distance']}  ({item['via']})")
    return board


def main():
    if not os.path.exists(agent.STORE):
        print("No store found — seeding…")
        seed.build()
    conn = agent.connect()
    try:
        print("Contexts in the graph:")
        for place in agent.list_contexts(conn):
            routines = ", ".join(r["name"] for r in place["routines"])
            print(f"  {place['name']}: people={place['people']} "
                  f"routines=[{routines}]")

        school = show_board(conn, "morning-meeting",
                            "AT SCHOOL, with Ms. Rivera — Morning Meeting")
        home = show_board(conn, "morning-routine",
                          "AT HOME, with Rosa — Morning Routine")

        school_texts = {b["text"] for b in school}
        home_texts = {b["text"] for b in home}
        print(f"\nBoards differ: {len(school_texts ^ home_texts)} phrases "
              f"appear on one board but not the other.")

        target = "five-more-minutes"
        before = next(b for b in home if b["id"] == target)
        print(f"\nLearning check: tapping '{before['text']}' "
              f"(rank #{[b['id'] for b in home].index(target) + 1}, "
              f"score {before['score']}) 5 times…")
        for _ in range(5):
            state = agent.record_use(conn, target, "morning-routine")
        print(f"  write-back: uses now {state['uses']}, "
              f"USED_IN weight now {state['weight_in_routine']}")
        home2 = show_board(conn, "morning-routine",
                           "AT HOME — Morning Routine, after learning")
        after = next(b for b in home2 if b["id"] == target)
        print(f"\n'{after['text']}' moved to rank "
              f"#{[b['id'] for b in home2].index(target) + 1} "
              f"(score {before['score']} -> {after['score']}). "
              f"The board learned.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
