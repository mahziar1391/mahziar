from datetime import datetime
from pathlib import Path
import os
import sqlite3
import socket

from flask import Flask, jsonify, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "chat.db"

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "supersecretkey")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

active_sessions = {}
users = set()


def get_db_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            text TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def save_message(username, text, timestamp):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO messages (username, text, timestamp) VALUES (?, ?, ?)",
        (username, text, timestamp),
    )
    conn.commit()
    conn.close()


def get_recent_messages(limit=200):
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT username, text, timestamp FROM messages ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in reversed(rows)]


def get_message_count():
    conn = get_db_connection()
    row = conn.execute("SELECT COUNT(*) AS count FROM messages").fetchone()
    conn.close()
    return row["count"] if row else 0


def get_local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def get_share_url():
    return f"http://{get_local_ip()}:5000"


def update_user_record(username):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO users (username, updated_at) VALUES (?, ?)"
        " ON CONFLICT(username) DO UPDATE SET updated_at = excluded.updated_at",
        (username, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def status():
    return jsonify({"status": "ok", "users": len(users), "messages": get_message_count()})


@app.route("/api/local_address")
def local_address():
    return jsonify({"local_url": get_share_url()})


@app.route("/api/users")
def api_users():
    return jsonify({"online": sorted(users)})


@socketio.on("connect")
def handle_connect():
    emit("system_message", {"text": "Connected to the messenger server."})


@socketio.on("join")
def handle_join(data):
    username = (data.get("username") or "").strip()
    if not username:
        emit("error_message", {"text": "Username is required."})
        return
    if username in users:
        emit("error_message", {"text": "This username is already in use."})
        return

    sid = request.sid
    users.add(username)
    active_sessions[sid] = username
    update_user_record(username)
    join_room("global")

    emit("user_update", {"users": sorted(users)}, room="global")
    emit("user_joined", {"username": username}, room="global")
    emit("chat_history", {"messages": get_recent_messages()})
    emit("system_message", {"text": f"{username} joined the chat."}, room="global")


@socketio.on("send_message")
def handle_send_message(data):
    username = (data.get("username") or "").strip()
    text = (data.get("text") or "").strip()
    if not username or not text:
        emit("error_message", {"text": "Username and message text are required."})
        return

    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    message = {"username": username, "text": text, "timestamp": timestamp}
    save_message(username, text, timestamp)
    emit("new_message", message, room="global")


@socketio.on("typing")
def handle_typing(data):
    username = (data.get("username") or "").strip()
    if username:
        emit("typing", {"username": username}, room="global", include_self=False)


@socketio.on("leave")
def handle_leave():
    sid = request.sid
    username = active_sessions.pop(sid, None)
    if not username:
        return

    users.discard(username)
    leave_room("global")
    emit("user_update", {"users": sorted(users)}, room="global")
    emit("user_left", {"username": username}, room="global")
    emit("system_message", {"text": f"{username} left the chat."}, room="global")


@socketio.on("disconnect")
def handle_disconnect():
    sid = request.sid
    username = active_sessions.pop(sid, None)
    if not username:
        return

    users.discard(username)
    emit("user_update", {"users": sorted(users)}, room="global")
    emit("user_left", {"username": username}, room="global")
    emit("system_message", {"text": f"{username} disconnected."}, room="global")


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
