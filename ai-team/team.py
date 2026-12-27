"""Small, offline handoff board. No agent can publish from this program."""
import json
import sqlite3
import sys
import argparse

transitions = {
    ("new","plan"): ("coordinator","planned"),
    ("planned","build"): ("builder","built"),
    ("built","reject"): ("reviewer","planned"),
    ("built","verify"): ("reviewer","verified"),
    ("verified","approve"): ("owner","ready")
}


def handoff(conn, task, action, actor, note):
    if not task.strip() or not note.strip():
        raise ValueError("Require a ticket and evidence")
    conn.execute("BEGIN IMMEDIATE")
    with conn:
        row = conn.execute("SELECT state FROM events WHERE task=? ORDER BY id DESC LIMIT 1", (task,)).fetchone()
        state = row[0] if row else "new"
        rule = transitions.get((state, action))
        if not rule or rule[0] != actor:
            raise ValueError("Action or role not allowed for this state")
        conn.execute("INSERT INTO events(task,state,actor,note) VALUES(?,?,?,?)", (task,rule[1],actor,note))
    return rule[1]


def open_board(path):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,task TEXT,state TEXT,actor TEXT,note TEXT)")
    return conn


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--db", default=":memory:")
    cli.add_argument("step", nargs="*")
    args = cli.parse_args()
    db = open_board(args.db)
    if args.step:
        if len(args.step)!=4:
            cli.error("Use TASK ACTION ROLE NOTE")
        print(handoff(db, *args.step))
    elif args.db == ":memory:":
        for action, actor, note in [
            ("plan","coordinator","Check duplicates"),
            ("build","builder","Added event IDs"),
            ("reject","reviewer","Blank IDs still count"),
            ("build","builder","Skip blank IDs"),
            ("verify","reviewer","Replay and blank cases passed")]:
            print(handoff(db, "clicks", action, actor, note), note)
    else:
        for event in db.execute("SELECT * FROM events ORDER BY id"):
            print(json.dumps(event))
