from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'apex_predator_secret'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Initialize database
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- CONTEXT PROCESSOR ---
# This makes 'user' available in EVERY template automatically
@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        conn.close()
    return dict(user=user)

@app.route('/')
@app.route('/index')
def index():
    return render_template('homepage.html')

@app.route('/signup', methods=['POST'])
def signup():
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    email = request.form.get('email')
    password = request.form.get('password')

    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO users (first_name, last_name, email, password) VALUES (?, ?, ?, ?)',
                     (first_name, last_name, email, password))
        conn.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for('index'))
    except sqlite3.IntegrityError:
        flash("Error: This email is already registered.", "danger")
        return redirect(url_for('index'))
    finally:
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ? AND password = ?',
                        (email, password)).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']
        flash(f"Welcome back, {user['first_name']}!", "success")
        return redirect(url_for('index'))
    else:
        flash("Invalid email or password.", "danger")
        return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for('index'))

# --- CLEAN ROUTES (No .html in the URL) ---

@app.route('/fighters')
def fighters():
    return render_template('fighters.html')

@app.route('/tickets')
def tickets():
    return render_template('tickets.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# Redirect legacy .html requests to the clean routes
@app.route('/homepage.html')
def legacy_home():
    return redirect(url_for('index'))

@app.route('/fighters.html')
def legacy_fighters():
    return redirect(url_for('fighters'))

@app.route('/tickets.html')
def legacy_tickets():
    return redirect(url_for('tickets'))

@app.route('/contact.html')
def legacy_contact():
    return redirect(url_for('contact'))

if __name__ == '__main__':
    app.run(debug=True)