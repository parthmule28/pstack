"""Runs queued jobs. Start as many workers as you need."""
import sqlite3
import subprocess
import sys
import time


def connect(path):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, command TEXT, state TEXT DEFAULT 'queued')")
    return db


def claim(db):
    row = db.execute("SELECT id, command FROM jobs WHERE state = 'queued' ORDER BY id LIMIT 1").fetchone()
    if row:
        db.execute("UPDATE jobs SET state = 'running' WHERE id = ?", (row[0],))
        db.commit()
    return row


def finish(db, job_id):
    db.execute("UPDATE jobs SET state = 'done' WHERE id = ?", (job_id,))
    db.commit()


def main():
    db = connect(sys.argv[1])
    while True:
        job = claim(db)
        if job is None:
            time.sleep(1)
            continue
        subprocess.run(job[1], shell=True)
        finish(db, job[0])


if __name__ == "__main__":
    main()
