
from flask import Flask, render_template, request, redirect, url_for, session, flash
import psycopg2
from psycopg2 import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'excel_secret_key'

DB_CONFIG = {
    'host': 'localhost',
    'database': 'postgres',
    'port': 5432,
    'user': 'postgres',
    'password': 'Ifynwagod1989#'
}

def get_connection():
    try:
        return psycopg2.connect(**DB_CONFIG)
    except Error as e:
        print("Database connection error:", e)


def create_table():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS excell_students (
                id SERIAL PRIMARY KEY,
                firstname VARCHAR(50),
                surname VARCHAR(50),
                email VARCHAR(100) UNIQUE,
                phone VARCHAR(20),
                course VARCHAR(50),
                username VARCHAR(50) UNIQUE,
                password TEXT
            );
        ''')
        conn.commit()
        cur.close()
        conn.close()
    except Error as e:
        print("Error creating table:", e)


def student_exists(email, username):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM excell_students WHERE email = %s OR username = %s", (email, username))
        result = cur.fetchone()
        cur.close()
        conn.close()
        return result is not None
    except Error as e:
        print("Error checking existence:", e)
        return False


def save_details(firstname, surname, email, phone, course, username, password):
    try:
        conn = get_connection()
        cur = conn.cursor()
        hashed_password = generate_password_hash(password)
        cur.execute('''
            INSERT INTO excell_students (firstname, surname, email, phone, course, username, password)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', (firstname, surname, email, phone, course, username, hashed_password))
        conn.commit()
        cur.close()
        conn.close()
    except Error as e:
        print("Error saving student:", e)


def find_student_by_email_or_username(identifier):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM excell_students WHERE email = %s OR username = %s", (identifier, identifier))
        student = cur.fetchone()
        cur.close()
        conn.close()
        return student
    except Error as e:
        print("Error finding student:", e)
        return None

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        firstname = request.form['firstname'].strip()
        surname = request.form['surname'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        course = request.form['course'].strip()
        username = request.form['username'].strip()
        password = request.form['password']

        if not all([firstname, surname, email, phone, course, username, password]):
            flash("All fields are required!", "danger")
            return render_template('register.html')

        create_table()

        if student_exists(email, username):
            flash("Email or Username already exists. Please use a different one.", "warning")
            return render_template('register.html')

        save_details(firstname, surname, email, phone, course, username, password)
        flash("Details Successfully Registered", "success")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form['identifier'].strip()
        password = request.form['password']

        if not identifier or not password:
            flash("Please enter both identifier and password", "danger")
            return render_template('login.html')

        student = find_student_by_email_or_username(identifier)
        if student and check_password_hash(student[7], password):
            session['student'] = {
                'id': student[0],
                'firstname': student[1],
                'surname': student[2],
                'email': student[3],
                'phone': student[4],
                'course': student[5],
                'username': student[6]
            }
            return redirect(url_for('dashboard'))
        else:
            flash("LOGIN FAILED. Invalid credentials", "danger")

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    if 'student' not in session:
        return redirect(url_for('login'))
    student = session['student']
    return render_template('dashboard.html', student=student)


@app.route('/logout')
def logout():
    session.pop('student', None)
    return redirect(url_for('home'))


if __name__ == '__main__':
    print("Running Excel Vocational College app")
    app.run(debug=True)
