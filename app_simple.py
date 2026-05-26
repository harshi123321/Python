from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
import os

app = Flask(__name__, template_folder='app/templates')
app.secret_key = 'orphanage_helping_hands_secret_key_2024'

# Database setup
def init_db():
    conn = sqlite3.connect('orphanage.db')
    cursor = conn.cursor()
    
    # Create admin table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create orphanage table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orphanage (
            orphanage_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            address TEXT,
            city TEXT,
            state TEXT,
            country TEXT,
            registration_number TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            approved_at TIMESTAMP,
            approved_by INTEGER
        )
    ''')
    
    # Insert default admin if not exists
    cursor.execute('SELECT COUNT(*) FROM admin WHERE username = ?', ('admin',))
    if cursor.fetchone()[0] == 0:
        hashed_pw = generate_password_hash('admin123')
        cursor.execute('''
            INSERT INTO admin (username, password, email, full_name) 
            VALUES (?, ?, ?, ?)
        ''', ('admin', hashed_pw, 'admin@orphanage.com', 'System Administrator'))
    
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect('orphanage.db')
    conn.row_factory = sqlite3.Row
    return conn

# Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Orphanage Helping Hands</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-hands-helping me-2"></i>Orphanage Helping Hands
                </a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/login">Login</a>
                </div>
            </div>
        </nav>
        
        <section class="hero-section bg-gradient text-white py-5" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <div class="container">
                <div class="row align-items-center">
                    <div class="col-lg-6">
                        <h1 class="display-4 fw-bold mb-4">Making a Difference Together</h1>
                        <p class="lead mb-4">Connect orphanages with donors and volunteers. Every contribution matters.</p>
                        <div class="d-flex gap-3">
                            <a href="/login" class="btn btn-light btn-lg">Login</a>
                            <a href="/register" class="btn btn-outline-light btn-lg">Register</a>
                        </div>
                    </div>
                    <div class="col-lg-6 text-center">
                        <i class="fas fa-hands-helping display-1 opacity-75"></i>
                    </div>
                </div>
            </div>
        </section>
        
        <section class="py-5">
            <div class="container">
                <h2 class="text-center mb-5">How It Works</h2>
                <div class="row g-4">
                    <div class="col-md-4">
                        <div class="card h-100 text-center">
                            <div class="card-body">
                                <i class="fas fa-home fa-3x text-primary mb-3"></i>
                                <h5>Orphanages</h5>
                                <p>Register and post your needs</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card h-100 text-center">
                            <div class="card-body">
                                <i class="fas fa-heart fa-3x text-danger mb-3"></i>
                                <h5>Donors</h5>
                                <p>Browse requests and donate</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card h-100 text-center">
                            <div class="card-body">
                                <i class="fas fa-users fa-3x text-success mb-3"></i>
                                <h5>Volunteers</h5>
                                <p>Share your skills and time</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>
    </body>
    </html>
    '''

@app.route('/login')
def login():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Login - Orphanage Helping Hands</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-hands-helping me-2"></i>Orphanage Helping Hands
                </a>
            </div>
        </nav>
        
        <div class="container py-5">
            <div class="row justify-content-center">
                <div class="col-md-6 col-lg-5">
                    <div class="card shadow">
                        <div class="card-body p-4">
                            <div class="text-center mb-4">
                                <i class="fas fa-hands-helping fa-3x text-primary mb-3"></i>
                                <h3>Welcome Back</h3>
                                <p class="text-muted">Login to your account</p>
                            </div>
                            
                            <form method="POST" action="/login_submit">
                                <div class="mb-3">
                                    <label class="form-label">Login As</label>
                                    <select class="form-select" name="user_type" required>
                                        <option value="">Select User Type</option>
                                        <option value="admin">Admin</option>
                                        <option value="orphanage">Orphanage</option>
                                        <option value="donor">Donor</option>
                                        <option value="volunteer">Volunteer</option>
                                    </select>
                                </div>
                                
                                <div class="mb-3">
                                    <label class="form-label">Username</label>
                                    <div class="input-group">
                                        <span class="input-group-text"><i class="fas fa-user"></i></span>
                                        <input type="text" class="form-control" name="username" required>
                                    </div>
                                </div>
                                
                                <div class="mb-3">
                                    <label class="form-label">Password</label>
                                    <div class="input-group">
                                        <span class="input-group-text"><i class="fas fa-lock"></i></span>
                                        <input type="password" class="form-control" name="password" required>
                                    </div>
                                </div>
                                
                                <button type="submit" class="btn btn-primary w-100 mb-3">
                                    <i class="fas fa-sign-in-alt me-2"></i>Login
                                </button>
                            </form>
                            
                            <div class="text-center">
                                <p class="mb-0">Don't have an account?</p>
                                <a href="/register" class="btn btn-outline-primary btn-sm mt-2">Register Here</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/register')
def register():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Register - Orphanage Helping Hands</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-hands-helping me-2"></i>Orphanage Helping Hands
                </a>
            </div>
        </nav>
        
        <div class="container py-5">
            <div class="row justify-content-center">
                <div class="col-lg-8">
                    <div class="card shadow">
                        <div class="card-header bg-primary text-white">
                            <h4 class="mb-0">Choose Registration Type</h4>
                        </div>
                        <div class="card-body p-4">
                            <div class="row g-4">
                                <div class="col-md-4">
                                    <div class="card text-center h-100">
                                        <div class="card-body">
                                            <i class="fas fa-building fa-2x text-info mb-3"></i>
                                            <h5>Orphanage</h5>
                                            <p>Register your orphanage</p>
                                            <a href="/orphanage_register" class="btn btn-outline-primary">Register</a>
                                        </div>
                                    </div>
                                </div>
                                <div class="col-md-4">
                                    <div class="card text-center h-100">
                                        <div class="card-body">
                                            <i class="fas fa-hand-holding-heart fa-2x text-danger mb-3"></i>
                                            <h5>Donor</h5>
                                            <p>Make a difference today</p>
                                            <a href="/donor_register" class="btn btn-outline-danger">Register</a>
                                        </div>
                                    </div>
                                </div>
                                <div class="col-md-4">
                                    <div class="card text-center h-100">
                                        <div class="card-body">
                                            <i class="fas fa-hands-helping fa-2x text-success mb-3"></i>
                                            <h5>Volunteer</h5>
                                            <p>Share your time and skills</p>
                                            <a href="/volunteer_register" class="btn btn-outline-success">Register</a>
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div class="text-center mt-4">
                                <p class="mb-0">Already have an account?</p>
                                <a href="/login" class="btn btn-primary">Login Here</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/login_submit', methods=['POST'])
def login_submit():
    username = request.form['username']
    password = request.form['password']
    user_type = request.form['user_type']
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        if user_type == 'admin':
            cursor.execute("SELECT * FROM admin WHERE username = ?", (username,))
            user = cursor.fetchone()
            id_field = 'admin_id'
        else:
            user = None
            
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user[id_field]
            session['username'] = user['username']
            session['user_type'] = user_type
            session['full_name'] = user.get('full_name', 'Admin')
            
            flash('Login successful!', 'success')
            return redirect('/dashboard')
        else:
            flash('Invalid username or password.', 'danger')
            return redirect('/login')
            
    except Exception as e:
        flash(f'Login error: {e}', 'danger')
        return redirect('/login')
    finally:
        conn.close()

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    
    user_type = session.get('user_type')
    
    if user_type == 'admin':
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Admin Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        </head>
        <body>
            <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
                <div class="container">
                    <a class="navbar-brand" href="/">
                        <i class="fas fa-hands-helping me-2"></i>Orphanage Helping Hands
                    </a>
                    <div class="navbar-nav ms-auto">
                        <span class="navbar-text me-3">Welcome, Admin!</span>
                        <a class="nav-link" href="/logout">Logout</a>
                    </div>
                </div>
            </nav>
            
            <div class="container-fluid py-4">
                <h1 class="h3 mb-4">Admin Dashboard</h1>
                
                <div class="row mb-4">
                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-primary shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-primary text-uppercase mb-1">Total Orphanages</div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="fas fa-home fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-success shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-success text-uppercase mb-1">Total Donors</div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="fas fa-heart fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-info shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-info text-uppercase mb-1">Total Volunteers</div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="fas fa-users fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="col-xl-3 col-md-6 mb-4">
                        <div class="card border-left-warning shadow h-100 py-2">
                            <div class="card-body">
                                <div class="row align-items-center">
                                    <div class="col mr-2">
                                        <div class="text-xs font-weight-bold text-warning text-uppercase mb-1">Pending Approvals</div>
                                        <div class="h5 mb-0 font-weight-bold text-gray-800">0</div>
                                    </div>
                                    <div class="col-auto">
                                        <i class="fas fa-clock fa-2x text-gray-300"></i>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="card shadow mb-4">
                    <div class="card-header py-3">
                        <h6 class="m-0 font-weight-bold text-primary">System Status</h6>
                    </div>
                    <div class="card-body">
                        <div class="alert alert-success">
                            <i class="fas fa-check-circle me-2"></i>
                            System is running successfully!
                        </div>
                        <p>Welcome to the Admin Dashboard. The system is fully operational.</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''
    else:
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
                <div class="container">
                    <a class="navbar-brand" href="/">
                        <i class="fas fa-hands-helping me-2"></i>Orphanage Helping Hands
                    </a>
                    <div class="navbar-nav ms-auto">
                        <span class="navbar-text me-3">Welcome, {session.get('full_name')}!</span>
                        <a class="nav-link" href="/logout">Logout</a>
                    </div>
                </div>
            </nav>
            
            <div class="container py-5">
                <div class="row">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-body">
                                <h2>Welcome to Your Dashboard!</h2>
                                <p>You are logged in as: {user_type}</p>
                                <p>This is a working demo. Full functionality coming soon!</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/orphanage_register')
def orphanage_register():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Orphanage Registration</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/">
                    <i class="fas fa-hands-helping me-2"></i>Orphanage Helping Hands
                </a>
            </div>
        </nav>
        
        <div class="container py-5">
            <div class="row justify-content-center">
                <div class="col-lg-8">
                    <div class="card shadow">
                        <div class="card-header bg-primary text-white">
                            <h4>Orphanage Registration</h4>
                        </div>
                        <div class="card-body">
                            <form method="POST" action="/orphanage_register_submit">
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Orphanage Name</label>
                                        <input type="text" class="form-control" name="name" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Registration Number</label>
                                        <input type="text" class="form-control" name="registration_number" required>
                                    </div>
                                </div>
                                
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Username</label>
                                        <input type="text" class="form-control" name="username" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Password</label>
                                        <input type="password" class="form-control" name="password" required>
                                    </div>
                                </div>
                                
                                <div class="row">
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Email</label>
                                        <input type="email" class="form-control" name="email" required>
                                    </div>
                                    <div class="col-md-6 mb-3">
                                        <label class="form-label">Phone</label>
                                        <input type="tel" class="form-control" name="phone">
                                    </div>
                                </div>
                                
                                <div class="mb-3">
                                    <label class="form-label">Address</label>
                                    <textarea class="form-control" name="address" rows="3"></textarea>
                                </div>
                                
                                <button type="submit" class="btn btn-primary btn-lg w-100">Register Orphanage</button>
                            </form>
                            
                            <div class="text-center mt-3">
                                <a href="/login" class="btn btn-outline-primary">Back to Login</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/orphanage_register_submit', methods=['POST'])
def orphanage_register_submit():
    name = request.form['name']
    username = request.form['username']
    password = request.form['password']
    email = request.form['email']
    phone = request.form.get('phone', '')
    address = request.form.get('address', '')
    registration_number = request.form['registration_number']
    
    hashed_password = generate_password_hash(password)
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO orphanage (name, username, password, email, phone, address, registration_number)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, username, hashed_password, email, phone, address, registration_number))
        conn.commit()
        
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Registration Successful</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="bg-light">
            <div class="container py-5">
                <div class="row justify-content-center">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body text-center">
                                <i class="fas fa-check-circle fa-4x text-success mb-3"></i>
                                <h3>Registration Successful!</h3>
                                <p>Your orphanage has been registered. Please wait for admin approval.</p>
                                <a href="/login" class="btn btn-primary">Go to Login</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''
        
    except Exception as e:
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Registration Error</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="bg-light">
            <div class="container py-5">
                <div class="row justify-content-center">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body text-center">
                                <i class="fas fa-exclamation-triangle fa-4x text-danger mb-3"></i>
                                <h3>Registration Error</h3>
                                <p>Error: {str(e)}</p>
                                <a href="/orphanage_register" class="btn btn-primary">Try Again</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''
    finally:
        conn.close()

@app.route('/donor_register')
def donor_register():
    return '<h1>Donor Registration - Coming Soon!</h1><a href="/register">Back</a>'

@app.route('/volunteer_register')
def volunteer_register():
    return '<h1>Volunteer Registration - Coming Soon!</h1><a href="/register">Back</a>'

if __name__ == '__main__':
    init_db()
    print("Starting Orphanage Helping Hands Application...")
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("Admin Login: username='admin', password='admin123'")
    app.run(debug=True, port=5000)
