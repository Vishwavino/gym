from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def get_db():
    conn = sqlite3.connect("gym.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def dashboard():
    conn = get_db()

    members = conn.execute("SELECT COUNT(*) FROM members").fetchone()[0]
    trainers = conn.execute("SELECT COUNT(*) FROM trainers").fetchone()[0]

    conn.close()

    return render_template("dashboard.html",
                           members=members,
                           trainers=trainers)


@app.route("/members")
def members():
    conn = get_db()
    data = conn.execute("SELECT * FROM members").fetchall()
    conn.close()
    return render_template("members.html", members=data)

@app.route("/add_member", methods=["GET","POST"])
def add_member():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        phone = request.form["phone"]
        gender = request.form["gender"]
        plan = request.form["plan"]
        date = request.form["date"]

        photo = request.files.get("photo")

        filename = ""

        if photo:
            filename = photo.filename
            photo.save("static/uploads/" + filename)

        conn = sqlite3.connect("gym.db")

        conn.execute("""
        INSERT INTO members(name,age,phone,gender,plan,date,photo)
        VALUES(?,?,?,?,?,?,?)
        """,(name,age,phone,gender,plan,date,filename))

        conn.commit()
        conn.close()

        return redirect("/members")

    return render_template("add_member.html")

@app.route("/add_trainer", methods=["POST"])
def add_trainer():

    name = request.form["name"]
    specialty = request.form["specialty"]

    conn = sqlite3.connect("gym.db")

    conn.execute(
        "INSERT INTO trainers (name, specialty) VALUES (?, ?)",
        (name, specialty)
    )

    conn.commit()
    conn.close()

    return redirect("/trainers")

@app.route("/trainers")
def trainers():

    conn = sqlite3.connect("gym.db")
    conn.row_factory = sqlite3.Row

    trainers = conn.execute("SELECT * FROM trainers").fetchall()

    conn.close()

    return render_template("trainers.html", trainers=trainers)

def create_tables():

    conn = sqlite3.connect("gym.db")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS members(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age INTEGER,
        phone TEXT,
        gender TEXT,
        plan TEXT,
        date TEXT,
        photo TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS trainers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        specialty TEXT
    )
    """)
 

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)


   