from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__, template_folder='template')
DB_NAME = 'daalt.db'

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/coaches')
def coaches():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    coaches = conn.execute('''
        SELECT c.cid, c.cname, p.pname AS position_name, c.image as image
        FROM coach c
        JOIN position p ON c.pid = p.pid
    ''').fetchall()

    conn.close()
    return render_template('coaches.html', coaches=coaches)

@app.route('/coach/delete/<int:id>')
def delete_coach(id):
    conn = sqlite3.connect(DB_NAME)
    print("aaa")
    conn.execute('DELETE FROM coach WHERE cid=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('coaches'))

@app.route('/coach/edit/<int:id>', methods=['GET', 'POST'])
def edit_coach(id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    if request.method == 'POST':
        fullname = request.form['fullname']
        position_id = request.form['position']
        achievements = request.form['achievements']   # ⭐ ЭНЭ ЧУХАЛ

        image_file = request.files['image']
        old_image = request.form['old_image']
        filename = old_image

        if image_file and image_file.filename != '':
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        conn.execute('''
            UPDATE coach
            SET cname=?,
                pid=?,
                achievements=?,
                image=?
            WHERE cid=?
        ''', (fullname, position_id, achievements, filename, id))

        conn.commit()
        conn.close()
        return redirect(url_for('coaches'))

    coach = conn.execute(
        'SELECT * FROM coach WHERE cid=?', (id,)
    ).fetchone()

    positions = conn.execute('SELECT * FROM position').fetchall()
    conn.close()

    return render_template(
        'coach_edit.html',
        coach=coach,
        positions=positions
    )


@app.route('/coach/add', methods=['GET', 'POST'])
def add_coach():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    if request.method == 'POST':
        fullname = request.form['fullname']
        position_id = request.form['position']
        achievements = request.form['achievements']

        image_file = request.files['image']
        filename = None

        if image_file and image_file.filename != '':
            filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        conn.execute(
            'INSERT INTO coach (cname, pid, achievements, image) VALUES (?, ?, ?, ?)',
            (fullname, position_id, achievements, filename)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('coaches'))

    positions = conn.execute('SELECT * FROM position').fetchall()
    conn.close()
    return render_template('coach_add.html', positions=positions)


@app.route('/members', methods=['GET', 'POST'])
def members():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        fullname = request.form['fullname']
        membership_type_id = request.form['membership_type']
        conn.execute('INSERT INTO member (mname, mtid) VALUES (?, ?)', (fullname, membership_type_id))
        conn.commit()
    members = conn.execute('SELECT m.mid, m.mname, mt.mtname as membership_name FROM member m JOIN membershipType mt ON m.mtid=mt.mtid').fetchall()
    membership_types = conn.execute('SELECT * FROM membershipType').fetchall()
    conn.close()
    return render_template('members.html', members=members, membership_types=membership_types)


@app.route('/member/delete/<int:id>')
def delete_member(id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('DELETE FROM member WHERE mid=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('members'))


@app.route('/member/edit/<int:id>', methods=['GET', 'POST'])
def edit_member(id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        fullname = request.form['fullname']
        membership_type_id = request.form['membership_type']
        conn.execute('UPDATE member SET mname=?, mtid=? WHERE mid=?', (fullname, membership_type_id, id))
        conn.commit()
        conn.close()
        return redirect(url_for('members'))
    member = conn.execute('SELECT * FROM member WHERE mid=?', (id,)).fetchone()
    membership_types = conn.execute('SELECT * FROM membershipType').fetchall()
    conn.close()
    return render_template('edit_member.html', member=member, membership_types=membership_types)


@app.route('/exercises', methods=['GET', 'POST'])
def exercises():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        category_id = request.form['category']
        coach_id = request.form['coach']
        member_id = request.form['member']
        conn.execute('INSERT INTO Exercise (eid, cid, mid) VALUES (?, ?, ?)', ( category_id, coach_id, member_id))
        conn.commit()
    exercises = conn.execute('''
        SELECT e.eeid, ec.ename as category_name, c.cname as coach_name, m.mname as member_name
        FROM exercise e
        JOIN exerciseCategory ec ON e.eid = ec.eid
        JOIN coach c ON e.cid = c.cid
        JOIN member m ON e.mid = m.mid
    ''').fetchall()
    print(exercises)
    categories = conn.execute('SELECT * FROM exerciseCategory').fetchall()
    coaches = conn.execute('SELECT * FROM coach').fetchall()
    members = conn.execute('SELECT * FROM member').fetchall()
    conn.close()
    return render_template('exercises.html', exercises=exercises, categories=categories, coaches=coaches, members = members)

@app.route('/exercise/delete/<int:id>')
def delete_exercise(id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('DELETE FROM exercise WHERE eeid=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('exercises'))

@app.route('/exercise/edit/<int:id>', methods=['GET', 'POST'])
def edit_exercise(id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    if request.method == 'POST':
        member = request.form['member']
        category_id = request.form['category']
        coach_id = request.form['coach']
        conn.execute('UPDATE exercise SET  eid=?, cid=?, mid=? WHERE eeid=?', ( category_id, coach_id, member ,id))
        conn.commit()
        conn.close()
        return redirect(url_for('exercises'))
    exercise = conn.execute('SELECT * FROM exercise WHERE eeid=?', (id,)).fetchone()
    categories = conn.execute('SELECT * FROM exerciseCategory').fetchall()
    coaches = conn.execute('SELECT * FROM coach').fetchall()
    members = conn.execute('SELECT * FROM member').fetchall()
    conn.close()
    return render_template('edit_exercise.html', exercise=exercise, categories=categories, coaches=coaches, members = members)


@app.route('/coach/<int:id>')
def coach_profile(id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    # Coach info
    coach = conn.execute('''
        SELECT c.*, p.pname AS position_name
        FROM coach c
        JOIN position p ON c.pid = p.pid
        WHERE c.cid = ?
    ''', (id,)).fetchone()

    # Coach-ийн хариуцсан members
    members = conn.execute('''
        SELECT m.mname
        FROM member m
        JOIN exercise e ON m.mid = e.mid
        WHERE e.cid = ?
    ''', (id,)).fetchall()

    # Coach-ийн дасгалууд
    exercises = conn.execute('''
        SELECT ec.ename
        FROM exercise e
        JOIN exerciseCategory ec ON e.eid = ec.eid
        WHERE e.cid = ?
    ''', (id,)).fetchall()

    conn.close()
    return render_template(
        'coach_profile.html',
        coach=coach,
        members=members,
        exercises=exercises
    )



if __name__ == '__main__':
    app.run(debug=True)
