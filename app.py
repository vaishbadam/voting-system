from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-demo-secret-before-deployment"
DB_PATH = Path(__file__).with_name("voting.db")

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with connect() as con:
        con.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
        if con.execute("SELECT COUNT(*) FROM voters").fetchone()[0] == 0:
            con.executemany("INSERT INTO voters(voter_code,full_name) VALUES(?,?)", [
                ("STU1001","Aarav Sharma"),("STU1002","Diya Reddy"),
                ("STU1003","Kabir Rao"),("STU1004","Meera Patel"),
                ("STU1005","Ishaan Kumar"),("STU1006","Ananya Das")
            ])
        if con.execute("SELECT COUNT(*) FROM candidates").fetchone()[0] == 0:
            con.executemany("INSERT INTO candidates(name,group_name) VALUES(?,?)", [
                ("Riya Verma","Progress Panel"),("Arjun Nair","Student Voice"),
                ("Sara Khan","Unity Group")
            ])

@app.route("/")
def index():
    with connect() as con:
        candidates=con.execute("""
            SELECT c.id,c.name,c.group_name,COUNT(v.id) AS votes
            FROM candidates c LEFT JOIN votes v ON v.candidate_id=c.id
            GROUP BY c.id ORDER BY c.id
        """).fetchall()
        total=con.execute("SELECT COUNT(*) FROM votes").fetchone()[0]
    return render_template("index.html", candidates=candidates, total=total)

@app.route("/vote", methods=["POST"])
def cast_vote():
    voter_code=request.form.get("voter_code","").strip().upper()
    candidate_id=request.form.get("candidate_id","").strip()
    if not voter_code or not candidate_id:
        flash("Enter your voter code and choose a candidate.", "error")
        return redirect(url_for("index"))
    try:
        with connect() as con:
            voter=con.execute("SELECT id,full_name,has_voted FROM voters WHERE voter_code=?",(voter_code,)).fetchone()
            if voter is None:
                flash("Voter code not found. Use one of the demo voter codes in the README.", "error")
                return redirect(url_for("index"))
            if voter["has_voted"]:
                flash("This voter code has already been used to vote.", "error")
                return redirect(url_for("index"))
            candidate=con.execute("SELECT id FROM candidates WHERE id=?",(candidate_id,)).fetchone()
            if candidate is None:
                flash("Please select a valid candidate.", "error")
                return redirect(url_for("index"))
            con.execute("INSERT INTO votes(voter_id,candidate_id) VALUES(?,?)",(voter["id"],candidate["id"]))
            con.execute("UPDATE voters SET has_voted=1 WHERE id=?",(voter["id"],))
        flash("Vote recorded successfully. Thank you!", "success")
    except sqlite3.IntegrityError:
        flash("A vote has already been recorded for this voter.", "error")
    return redirect(url_for("index"))

@app.route("/admin")
def admin():
    with connect() as con:
        results=con.execute("""
            SELECT c.name,c.group_name,COUNT(v.id) AS votes
            FROM candidates c LEFT JOIN votes v ON v.candidate_id=c.id
            GROUP BY c.id ORDER BY votes DESC,c.name
        """).fetchall()
        voter_count=con.execute("SELECT COUNT(*) FROM voters").fetchone()[0]
        voted_count=con.execute("SELECT COUNT(*) FROM votes").fetchone()[0]
    return render_template("admin.html",results=results,voter_count=voter_count,voted_count=voted_count)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
