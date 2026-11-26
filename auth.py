"""Authentication and User Data Management using SQLite."""

import sqlite3
import os
import hashlib
import secrets
import time
from typing import Optional, Dict, Any, List

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "users.db")


def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                created_at REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS saved_scripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                voice TEXT NOT NULL,
                created_at REAL NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        conn.commit()


def hash_password(password: str, salt: Optional[str] = None) -> tuple:
    if not salt:
        salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return hashed, salt


def register_user(email: str, password: str) -> Dict[str, Any]:
    email = email.strip().lower()
    if not email or "@" not in email:
        return {"error": "A valid email address is required."}
    if len(password) < 6:
        return {"error": "Password must be at least 6 characters long."}

    hashed, salt = hash_password(password)
    now = time.time()

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (email, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
                (email, hashed, salt, now)
            )
            user_id = cursor.lastrowid
            token = secrets.token_urlsafe(32)
            cursor.execute(
                "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
                (token, user_id, now)
            )
            conn.commit()
            return {"success": True, "token": token, "user": {"id": user_id, "email": email}}
    except sqlite3.IntegrityError:
        return {"error": "An account with this email already exists."}


def login_user(email: str, password: str) -> Dict[str, Any]:
    email = email.strip().lower()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, email, password_hash, salt FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        if not row:
            return {"error": "Invalid email or password."}

        user_id, user_email, stored_hash, salt = row
        input_hash, _ = hash_password(password, salt)
        if input_hash != stored_hash:
            return {"error": "Invalid email or password."}

        token = secrets.token_urlsafe(32)
        cursor.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, ?)",
            (token, user_id, time.time())
        )
        conn.commit()
        return {"success": True, "token": token, "user": {"id": user_id, "email": user_email}}


def get_user_by_token(token: str) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT u.id, u.email FROM users u
            JOIN sessions s ON u.id = s.user_id
            WHERE s.token = ?
        """, (token,))
        row = cursor.fetchone()
        if row:
            return {"id": row[0], "email": row[1]}
    return None


def logout_user(token: str) -> None:
    if not token:
        return
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()


def save_user_script(user_id: int, title: str, content: str, voice: str) -> Dict[str, Any]:
    title = title.strip() or "Untitled Script"
    content = content.strip()
    if not content:
        return {"error": "Script content cannot be empty."}

    now = time.time()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO saved_scripts (user_id, title, content, voice, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, title, content, voice, now))
        script_id = cursor.lastrowid
        conn.commit()
        return {
            "success": True,
            "script": {
                "id": script_id,
                "title": title,
                "content": content,
                "voice": voice,
                "created_at": now
            }
        }


def get_user_scripts(user_id: int) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, title, content, voice, created_at
            FROM saved_scripts
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))
        rows = cursor.fetchall()
        return [
            {
                "id": r[0],
                "title": r[1],
                "content": r[2],
                "voice": r[3],
                "created_at": r[4]
            }
            for r in rows
        ]


def delete_user_script(user_id: int, script_id: int) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM saved_scripts WHERE id = ? AND user_id = ?", (script_id, user_id))
        conn.commit()
        return cursor.rowcount > 0


# Initialize tables upon import
init_db()
