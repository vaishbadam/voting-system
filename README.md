# College Voting System — Working Web Application

A small Flask + SQLite academic application. A voter enters a demo voter code, chooses a candidate, and submits one vote. The results page calculates totals from the database.

## Features
- Candidate list loaded from SQLite.
- Voter-code validation.
- One vote per voter enforced in application logic **and** by a database `UNIQUE` constraint on `votes.voter_id`.
- Vote saved in the `votes` table.
- Voter `has_voted` flag updated after a successful vote.
- Results page uses SQL `LEFT JOIN`, `COUNT`, and `GROUP BY`.

## Technology
- Python 3.10+
- Flask (web server and routes)
- SQLite (relational database)
- HTML templates + CSS

## Run locally (Windows)
1. Install Python 3.10+.
2. Extract this folder and open a terminal inside it.
3. Create a virtual environment: `py -m venv .venv`
4. Activate it: `.venv\\Scripts\\activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Start the app: `python app.py`
7. Open `http://127.0.0.1:5000` in your browser.

The database file `voting.db` is created automatically the first time the app starts. The demo records are inserted only when the voters/candidates tables are empty.

## Demo voter codes
- STU1001 — Aarav Sharma
- STU1002 — Diya Reddy
- STU1003 — Kabir Rao
- STU1004 — Meera Patel
- STU1005 — Ishaan Kumar
- STU1006 — Ananya Das

Use any one code once. Try submitting a second vote with the same code to see duplicate-vote prevention.

## How the application works

### 1. Database setup (`schema.sql`)
- `voters`: one row per eligible demo voter.
- `candidates`: candidate details.
- `votes`: one row per accepted vote.
- `votes.voter_id` is `UNIQUE`, so SQLite rejects a second vote from the same voter.
- Foreign keys connect votes to valid voters and candidates.

### 2. Startup (`init_db` in `app.py`)
- Creates the tables using `schema.sql`.
- Inserts fictional demo voters and candidates if the tables are empty.

### 3. Home page (`/`)
- The Flask route queries candidates.
- A `LEFT JOIN` keeps candidates visible even when they have zero votes.
- The page renders the voting form and candidate list.

### 4. Vote submission (`POST /vote`)
- Reads the voter code and candidate ID from the submitted form.
- Checks whether the voter code exists.
- Checks whether that voter has already voted.
- Checks whether the selected candidate exists.
- Inserts a row in `votes` and updates `voters.has_voted`.
- The database unique constraint is a second line of defence against duplicate votes.
- A success or error message is displayed after redirecting to the home page.

### 5. Results (`/admin`)
- Joins candidates with votes.
- `COUNT(v.id)` counts votes for each candidate.
- `GROUP BY` returns one result row per candidate.
- `ORDER BY` sorts candidates by vote count.

## Important SQL concepts
- DDL: `CREATE TABLE`
- DML: `INSERT`, `UPDATE`
- Constraints: `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `NOT NULL`, `CHECK`
- Queries: `SELECT`, `LEFT JOIN`, `COUNT`, `GROUP BY`, `ORDER BY`

## Test checklist
1. Open the home page and confirm three candidates appear.
2. Cast a vote using `STU1001`.
3. Open the results page and confirm the selected candidate's total increased.
4. Try `STU1001` again — the app should reject the duplicate.
5. Cast votes using other voter codes and watch the totals update.

## Reset the demo database
Stop the app, delete `voting.db`, then run `python app.py` again. The demo database will be recreated.

## Interview explanation
"I developed a college voting system using Python Flask and SQLite. I designed relational tables for voters, candidates and votes, connected them with foreign keys, and enforced one vote per voter using a UNIQUE constraint. The Flask routes validate a voter and candidate before inserting a vote. The results page uses joins and aggregation to calculate candidate-wise totals."

## Security and academic-use warning
This is a local classroom demonstration, not a production election system. It has demo voter codes, no authentication or authorization for administrators, and a publicly accessible results page. A real election system needs identity verification, secure authentication, privacy safeguards, auditability, threat modelling, access controls, and independent review. Do not deploy this demo for real voting.
