from flask import Flask, render_template, request, redirect, url_for, session
import pyodbc

app = Flask(__name__)
app.secret_key = "smart_voting_secret_key"

def get_db_connection():
    conn = pyodbc.connect(
        'DRIVER={SQL Server};'
        'SERVER=localhost\\SQLEXPRESS;'
        'DATABASE=SmartVotingSystem2;'
        'Trusted_Connection=yes;'
    )
    return conn

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/voter_login', methods=['GET', 'POST'])
def voter_login():

    if request.method == 'POST':

        voter_id = request.form['voter_id']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM Voter WHERE NID=? AND Password=? AND HasVoted=0",
            (voter_id, password)
        )

        voter = cursor.fetchone()

        conn.close()

        if voter:

            session['voter_nid'] = voter_id

            return redirect(url_for('voter_dashboard'))

        else:

            return render_template(
                'voter_login.html',
                error="Invalid login or already voted"
            )

    return render_template('voter_login.html')


@app.route('/voter_dashboard')
def voter_dashboard():

    if 'voter_nid' not in session:
        return redirect(url_for('voter_login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT CandidateID, Name, Party, Symbol FROM Candidate"
    )

    candidates = cursor.fetchall()

    conn.close()

    return render_template(
        'voter_dashboard.html',
        candidates=candidates
    )

@app.route('/cast_vote', methods=['POST'])
def cast_vote():

    if 'voter_nid' not in session:
        return redirect(url_for('voter_login'))

    nid = session['voter_nid']
    candidate_id = request.form['candidate_id']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT HasVoted FROM Voter WHERE NID=?",
        (nid,)
    )

    voter = cursor.fetchone()

    if voter and voter[0] == 0:

        cursor.execute(
            "INSERT INTO Vote (NID, CandidateID) VALUES (?, ?)",
            (nid, candidate_id)
        )

        cursor.execute(
            "UPDATE Voter SET HasVoted=1 WHERE NID=?",
            (nid,)
        )

        conn.commit()

    conn.close()

    session.pop('voter_nid', None)

    return render_template('vote_confirmation.html')


@app.route('/admin', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM Admin WHERE Username=? AND Password=?",
            (username, password)
        )

        admin = cursor.fetchone()

        conn.close()

        if admin:

            session['admin'] = username

            return redirect(url_for('admin_panel'))

        else:

            return render_template(
                'admin_login.html',
                error="Invalid login"
            )

    return render_template('admin_login.html')


@app.route('/admin_panel')
def admin_panel():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    return render_template('admin_panel.html')


@app.route('/add_candidate', methods=['GET', 'POST'])
def add_candidate():

    if 'admin' not in session:
        return redirect(url_for('admin_login'))

    if request.method == 'POST':

        name = request.form['name']
        party = request.form['party']
        symbol = request.form['symbol']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO Candidate (Name, Party, Symbol) VALUES (?, ?, ?)",
            (name, party, symbol)
        )

        conn.commit()

        conn.close()

        return redirect(url_for('admin_panel'))

    return render_template('add_candidate.html')

@app.route('/results')
def results():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            c.CandidateID,
            c.Name,
            c.Party,
            c.Symbol,
            COUNT(v.VoteID) AS TotalVotes

        FROM Candidate c

        LEFT JOIN Vote v
            ON c.CandidateID = v.CandidateID

        GROUP BY
            c.CandidateID,
            c.Name,
            c.Party,
            c.Symbol

        ORDER BY TotalVotes DESC
    """)

    results = cursor.fetchall()

    conn.close()

    return render_template(
        'result.html',
        results=results
    )


@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)