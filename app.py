from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
import datetime
import os
from config.config import get_db_config, get_sqlite_connection, init_sqlite_db

app = Flask(__name__)
app.secret_key = 'orphanage_helping_hands_secret_key_2024'

# Database configuration
db_config = get_db_config()

# Database connection function
def get_db_connection():
    try:
        connection = get_sqlite_connection()
        connection.row_factory = sqlite3.Row  # Enable dictionary-like access
        return connection
    except sqlite3.Error as e:
        print(f"Error connecting to SQLite Database: {e}")
        return None

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Role-based access decorators
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('user_type') != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def orphanage_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('user_type') != 'orphanage':
            flash('Access denied. Orphanage privileges required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def donor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('user_type') != 'donor':
            flash('Access denied. Donor privileges required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def volunteer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('user_type') != 'volunteer':
            flash('Access denied. Volunteer privileges required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return render_template('common/index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user_type = request.form['user_type']
        
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            
        try:
            if user_type == 'admin':
                cursor.execute("SELECT * FROM admin WHERE username = ?", (username,))
                user = cursor.fetchone()
                table_name = 'admin'
                id_field = 'admin_id'
            elif user_type == 'orphanage':
                cursor.execute("SELECT * FROM orphanage WHERE username = ? AND status = 'approved'", (username,))
                user = cursor.fetchone()
                table_name = 'orphanage'
                id_field = 'orphanage_id'
            elif user_type == 'donor':
                cursor.execute("SELECT * FROM donor WHERE username = ?", (username,))
                user = cursor.fetchone()
                table_name = 'donor'
                id_field = 'donor_id'
            elif user_type == 'volunteer':
                cursor.execute("SELECT * FROM volunteer WHERE username = ?", (username,))
                user = cursor.fetchone()
                table_name = 'volunteer'
                id_field = 'volunteer_id'
            
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user[id_field]
                session['username'] = user['username']
                session['user_type'] = user_type
                session['full_name'] = user.get('full_name', user.get('name', 'Admin'))
                
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'danger')
                
        except sqlite3.Error as e:
            flash(f'Login error: {e}', 'danger')
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    return render_template('common/login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_type = session.get('user_type')
    
    if user_type == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif user_type == 'orphanage':
        return redirect(url_for('orphanage_dashboard'))
    elif user_type == 'donor':
        return redirect(url_for('donor_dashboard'))
    elif user_type == 'volunteer':
        return redirect(url_for('volunteer_dashboard'))
    
    return redirect(url_for('index'))

# Admin routes
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        
        # Get statistics
        cursor.execute("SELECT COUNT(*) as total FROM orphanage")
        total_orphanages = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM orphanage WHERE status = 'pending'")
        pending_orphanages = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM donor")
        total_donors = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM volunteer")
        total_volunteers = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total, SUM(amount) as total_amount FROM donation WHERE status = 'confirmed'")
        donation_stats = cursor.fetchone()
        total_donations = donation_stats['total']
        total_amount = donation_stats['total_amount'] or 0
        
        cursor.close()
        connection.close()
        
        return render_template('admin/dashboard.html', 
                             total_orphanages=total_orphanages,
                             pending_orphanages=pending_orphanages,
                             total_donors=total_donors,
                             total_volunteers=total_volunteers,
                             total_donations=total_donations,
                             total_amount=total_amount)
    
    return render_template('admin/dashboard.html')

@app.route('/admin/orphanages')
@login_required
@admin_required
def admin_orphanages():
    connection = get_db_connection()
    orphanages = []
    
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM orphanage ORDER BY created_at DESC")
        orphanages = cursor.fetchall()
        cursor.close()
        connection.close()
    
    return render_template('admin/orphanages.html', orphanages=orphanages)

@app.route('/admin/approve_orphanage/<int:orphanage_id>')
@login_required
@admin_required
def approve_orphanage(orphanage_id):
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("UPDATE orphanage SET status = 'approved', approved_at = NOW(), approved_by = %s WHERE orphanage_id = %s", 
                      (session['user_id'], orphanage_id))
        connection.commit()
        cursor.close()
        connection.close()
        
        flash('Orphanage approved successfully!', 'success')
    
    return redirect(url_for('admin_orphanages'))

@app.route('/admin/reject_orphanage/<int:orphanage_id>')
@login_required
@admin_required
def reject_orphanage(orphanage_id):
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("UPDATE orphanage SET status = 'rejected' WHERE orphanage_id = %s", (orphanage_id,))
        connection.commit()
        cursor.close()
        connection.close()
        
        flash('Orphanage rejected.', 'warning')
    
    return redirect(url_for('admin_orphanages'))

# Orphanage routes
@app.route('/orphanage/register', methods=['GET', 'POST'])
def orphanage_register():
    if request.method == 'POST':
        # Get form data
        name = request.form['name']
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']
        city = request.form['city']
        state = request.form['state']
        country = request.form['country']
        registration_number = request.form['registration_number']
        
        # Hash password
        hashed_password = generate_password_hash(password)
        
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute("""
                    INSERT INTO orphanage (name, username, password, email, phone, address, city, state, country, registration_number)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (name, username, hashed_password, email, phone, address, city, state, country, registration_number))
                connection.commit()
                
                flash('Registration successful! Please wait for admin approval.', 'success')
                return redirect(url_for('login'))
                
            except Error as e:
                flash(f'Registration error: {e}', 'danger')
            finally:
                cursor.close()
                connection.close()
    
    return render_template('orphanage/register.html')

@app.route('/orphanage/dashboard')
@login_required
@orphanage_required
def orphanage_dashboard():
    connection = get_db_connection()
    stats = {}
    recent_donations = []
    requests = []
    
    if connection:
        cursor = connection.cursor(dictionary=True)
        
        # Get statistics
        cursor.execute("SELECT COUNT(*) as total FROM donation WHERE orphanage_id = %s AND status = 'confirmed'", 
                      (session['user_id'],))
        stats['total_donations'] = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM request WHERE orphanage_id = %s", 
                      (session['user_id'],))
        stats['total_requests'] = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as total FROM volunteer_registration WHERE orphanage_id = %s AND status = 'approved'", 
                      (session['user_id'],))
        stats['total_volunteers'] = cursor.fetchone()['total']
        
        cursor.execute("SELECT SUM(amount) as total FROM donation WHERE orphanage_id = %s AND status = 'confirmed'", 
                      (session['user_id'],))
        result = cursor.fetchone()
        stats['total_amount'] = result['total'] or 0
        
        # Get recent donations
        cursor.execute("""
            SELECT d.*, donor.full_name as donor_name 
            FROM donation d 
            JOIN donor ON d.donor_id = donor.donor_id 
            WHERE d.orphanage_id = %s 
            ORDER BY d.donation_date DESC 
            LIMIT 5
        """, (session['user_id'],))
        recent_donations = cursor.fetchall()
        
        # Get active requests
        cursor.execute("SELECT * FROM request WHERE orphanage_id = %s AND status = 'open' ORDER BY created_at DESC LIMIT 5", 
                      (session['user_id'],))
        requests = cursor.fetchall()
        
        cursor.close()
        connection.close()
    
    return render_template('orphanage/dashboard.html', stats=stats, recent_donations=recent_donations, requests=requests)

# Donor routes
@app.route('/donor/register', methods=['GET', 'POST'])
def donor_register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']
        city = request.form['city']
        state = request.form['state']
        country = request.form['country']
        
        hashed_password = generate_password_hash(password)
        
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute("""
                    INSERT INTO donor (full_name, username, password, email, phone, address, city, state, country)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (full_name, username, hashed_password, email, phone, address, city, state, country))
                connection.commit()
                
                flash('Registration successful! You can now login.', 'success')
                return redirect(url_for('login'))
                
            except Error as e:
                flash(f'Registration error: {e}', 'danger')
            finally:
                cursor.close()
                connection.close()
    
    return render_template('donor/register.html')

@app.route('/donor/dashboard')
@login_required
@donor_required
def donor_dashboard():
    connection = get_db_connection()
    stats = {}
    recent_donations = []
    requests = []
    
    if connection:
        cursor = connection.cursor(dictionary=True)
        
        # Get statistics
        cursor.execute("SELECT COUNT(*) as total, SUM(amount) as total_amount FROM donation WHERE donor_id = %s", 
                      (session['user_id'],))
        result = cursor.fetchone()
        stats['total_donations'] = result['total']
        stats['total_amount'] = result['total_amount'] or 0
        
        # Get recent donations
        cursor.execute("""
            SELECT d.*, o.name as orphanage_name 
            FROM donation d 
            JOIN orphanage o ON d.orphanage_id = o.orphanage_id 
            WHERE d.donor_id = %s 
            ORDER BY d.donation_date DESC 
            LIMIT 5
        """, (session['user_id'],))
        recent_donations = cursor.fetchall()
        
        # Get available requests
        cursor.execute("""
            SELECT r.*, o.name as orphanage_name 
            FROM request r 
            JOIN orphanage o ON r.orphanage_id = o.orphanage_id 
            WHERE r.status = 'open' 
            ORDER BY r.created_at DESC 
            LIMIT 10
        """)
        requests = cursor.fetchall()
        
        cursor.close()
        connection.close()
    
    return render_template('donor/dashboard.html', stats=stats, recent_donations=recent_donations, requests=requests)

# Volunteer routes
@app.route('/volunteer/register', methods=['GET', 'POST'])
def volunteer_register():
    if request.method == 'POST':
        full_name = request.form['full_name']
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']
        city = request.form['city']
        state = request.form['state']
        country = request.form['country']
        skills = request.form['skills']
        availability = request.form['availability']
        
        hashed_password = generate_password_hash(password)
        
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute("""
                    INSERT INTO volunteer (full_name, username, password, email, phone, address, city, state, country, skills, availability)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (full_name, username, hashed_password, email, phone, address, city, state, country, skills, availability))
                connection.commit()
                
                flash('Registration successful! You can now login.', 'success')
                return redirect(url_for('login'))
                
            except Error as e:
                flash(f'Registration error: {e}', 'danger')
            finally:
                cursor.close()
                connection.close()
    
    return render_template('volunteer/register.html')

@app.route('/volunteer/dashboard')
@login_required
@volunteer_required
def volunteer_dashboard():
    connection = get_db_connection()
    registrations = []
    available_requests = []
    
    if connection:
        cursor = connection.cursor(dictionary=True)
        
        # Get volunteer registrations
        cursor.execute("""
            SELECT vr.*, r.title, o.name as orphanage_name 
            FROM volunteer_registration vr 
            JOIN request r ON vr.request_id = r.request_id 
            JOIN orphanage o ON vr.orphanage_id = o.orphanage_id 
            WHERE vr.volunteer_id = %s 
            ORDER BY vr.applied_at DESC
        """, (session['user_id'],))
        registrations = cursor.fetchall()
        
        # Get available volunteer requests
        cursor.execute("""
            SELECT r.*, o.name as orphanage_name 
            FROM request r 
            JOIN orphanage o ON r.orphanage_id = o.orphanage_id 
            WHERE r.request_type = 'volunteer' AND r.status = 'open' 
            ORDER BY r.created_at DESC
        """)
        available_requests = cursor.fetchall()
        
        cursor.close()
        connection.close()
    
    return render_template('volunteer/dashboard.html', registrations=registrations, available_requests=available_requests)

if __name__ == '__main__':
    # Initialize database
    init_sqlite_db()
    print("Database initialized successfully!")
    print("Starting Flask application...")
    print("Open your browser and go to: http://localhost:5000")
    print("Default admin login: username='admin', password='admin123'")
    app.run(debug=True)
