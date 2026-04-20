from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app, supports_credentials=True)

app.secret_key = "12344567890-abcdefg"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT,
        type TEXT,
        image TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- AUTH ----------

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
    except:
        return jsonify({"error": "User already exists"}), 400

    conn.close()
    return jsonify({"message": "Registered successfully"})


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]
        return jsonify({"message": "Login success"})
    else:
        return jsonify({"error": "Invalid login"}), 401


@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


# ---------- CARDS ----------

@app.route("/add-card", methods=["POST"])
def add_card():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    name = request.form.get("name")
    type_ = request.form.get("type")
    file = request.files.get("image")

    filename = ""
    if file:
        filename = file.filename
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO cards (user_id, name, type, image) VALUES (?, ?, ?, ?)",
        (session["user_id"], name, type_, filename)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Card added"})


@app.route("/cards")
def get_cards():
    if "user_id" not in session:
        return jsonify([])

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name, type, image FROM cards WHERE user_id=?",
        (session["user_id"],)
    )

    rows = cursor.fetchall()
    conn.close()

    cards = [
        {"name": r[0], "type": r[1], "image": r[2]}
        for r in rows
    ]

    return jsonify(cards)


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)
