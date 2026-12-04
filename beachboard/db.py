"""SQLite setup and synthetic seed data."""

import hashlib
import os
import sqlite3
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash, check_password_hash

# FIXME: Password Storage Vulnerability Here (FIXED)
def password_hash(password: str) -> str:
    return generate_password_hash(password, method="scrypt")


def check_password(stored: str, password: str) -> bool:
    return check_password_hash(stored, password)
# FIX ME ENDS HERE

def get_db():
    if "db" not in g:
        path = current_app.config["DATABASE"]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


#Data Minimization flaw fixed for G6
USERS = [
    ("student1", "learn-security", "student", "Avery Nguyen", "avery@example.test"),
    ("student2", "learn-security", "student", "Blake Ramirez", "blake@example.test"),
    ("officer1", "learn-security", "officer", "Casey Patel", "casey@example.test"),
]

# admin1 is seeded from its stored hash.
#ADMIN = ("admin1", "459cea1e644eed0c981862ebfa45ca40", "admin", "Riley Chen", "riley@example.test"
ADMIN = ("admin1", "admin-test-123", "admin", "Riley Chen", "riley@example.test")

def init_db():
    db = get_db()
    db.executescript(Path(__file__).with_name("schema.sql").read_text())
    #Data Minimization flaw fixed for G6
    db.executemany(
        """INSERT INTO users
           (username, password_hash, role, display_name, email)
           VALUES (?, ?, ?, ?, ?)""",
        [(u, password_hash(p), r, n, e) for u, p, r, n, e in USERS + [ADMIN]],
    )
    db.executemany(
        "INSERT INTO clubs (name, description) VALUES (?, ?)",
        [
            ("Cybersecurity Club", "Weekly capture-the-flag practice and security talks."),
            ("Robotics Club", "Design, build, and test robots."),
            ("Game Development Club", "Create games and learn interactive design."),
        ],
    )
    ids = {row["username"]: row["id"] for row in db.execute("SELECT id, username FROM users")}
    db.executemany(
        "INSERT INTO memberships (user_id, club_id, club_role) VALUES (?, ?, ?)",
        [
            (ids["student1"], 1, "member"),
            (ids["officer1"], 1, "officer"),
            (ids["student2"], 2, "member"),
        ],
    )
    db.commit()


def ensure_database():
    path = current_app.config["DATABASE"]
    if not os.path.exists(path):
        init_db()
