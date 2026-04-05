from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database.db import get_db_connection, init_db
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_pg_system_change_in_production'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Ensure database is initialized before first request
def _init_app():
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')):
        init_db()

_init_app()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = 'student' # hardcode public registrations to always be students
        
        # Check if email exists
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        
        if user:
            flash('Email address already exists.', 'danger')
            conn.close()
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password)
        conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                     (name, email, hashed_password, role))
        conn.commit()
        conn.close()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']
            flash('Logged in successfully.', 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if session.get('role') != 'student':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('index'))
        
    # Search functionality
    search_location = request.args.get('location', '')
    max_rent = request.args.get('max_rent', '')
    search_amenities = request.args.get('amenities', '')
    
    query = 'SELECT * FROM pg_listings WHERE availability = 1'
    params = []
    
    if search_location:
        query += ' AND location LIKE ?'
        params.append(f'%{search_location}%')
    if max_rent:
        query += ' AND rent <= ?'
        params.append(max_rent)
    if search_amenities:
        query += ' AND amenities LIKE ?'
        params.append(f'%{search_amenities}%')
        
    conn = get_db_connection()
    pgs = conn.execute(query, params).fetchall()
    
    # Get user's bookings
    bookings = conn.execute('''
        SELECT b.id, b.status, b.date, p.name as pg_name, p.location 
        FROM bookings b
        JOIN pg_listings p ON b.pg_id = p.id
        WHERE b.user_id = ?
    ''', (session['user_id'],)).fetchall()
    
    # Fetch unique locations for the dropdown
    locations_data = conn.execute('SELECT DISTINCT location FROM pg_listings WHERE availability = 1').fetchall()
    locations = [row['location'] for row in locations_data if row['location']]
    
    conn.close()
    return render_template('dashboard_student.html', pgs=pgs, bookings=bookings, locations=locations)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if session.get('role') != 'admin':
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('index'))
        
    conn = get_db_connection()
    # Get own listings
    listings = conn.execute('SELECT * FROM pg_listings WHERE owner_id = ?', (session['user_id'],)).fetchall()
    
    # Get booking requests for owner's PGs
    booking_requests = conn.execute('''
        SELECT b.id, b.status, b.date, u.name as user_name, u.email as user_email, p.name as pg_name
        FROM bookings b
        JOIN pg_listings p ON b.pg_id = p.id
        JOIN users u ON b.user_id = u.id
        WHERE p.owner_id = ?
    ''', (session['user_id'],)).fetchall()
    
    conn.close()
    return render_template('dashboard_admin.html', listings=listings, booking_requests=booking_requests)

@app.route('/admin/register_admin', methods=['POST'])
@login_required
def register_admin():
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    name = request.form['name']
    email = request.form['email']
    password = request.form['password']
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    
    if user:
        flash('Email address already exists.', 'danger')
    else:
        hashed_password = generate_password_hash(password)
        conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                     (name, email, hashed_password, 'admin'))
        conn.commit()
        flash('New Admin registered successfully!', 'success')
        
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add_pg', methods=['POST'])
@login_required
def add_pg():
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    name = request.form['name']
    location = request.form['location']
    rent = request.form['rent']
    room_type = request.form['room_type']
    amenities = request.form['amenities']
    
    image_url = None
    if 'image' in request.files:
        image_file = request.files['image']
        if image_file.filename != '':
            filename = secure_filename(image_file.filename)
            upload_path = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
            os.makedirs(upload_path, exist_ok=True)
            image_file.save(os.path.join(upload_path, filename))
            image_url = url_for('static', filename=f"uploads/{filename}")
    
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO pg_listings (owner_id, name, location, rent, room_type, amenities, image)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (session['user_id'], name, location, rent, room_type, amenities, image_url))
    conn.commit()
    conn.close()
    
    flash('PG listing added successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit_pg/<int:pg_id>', methods=['GET', 'POST'])
@login_required
def edit_pg(pg_id):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    conn = get_db_connection()
    pg = conn.execute('SELECT * FROM pg_listings WHERE id = ? AND owner_id = ?', (pg_id, session['user_id'])).fetchone()
    
    if not pg:
        flash('PG not found or unauthorized.', 'danger')
        conn.close()
        return redirect(url_for('admin_dashboard'))
        
    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        rent = request.form['rent']
        room_type = request.form['room_type']
        amenities = request.form['amenities']
        availability = request.form.get('availability', type=int)
        
        image_url = pg['image']
        if 'image' in request.files:
            image_file = request.files['image']
            if image_file.filename != '':
                filename = secure_filename(image_file.filename)
                upload_path = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
                os.makedirs(upload_path, exist_ok=True)
                image_file.save(os.path.join(upload_path, filename))
                image_url = url_for('static', filename=f"uploads/{filename}")
                
        conn.execute('''
            UPDATE pg_listings
            SET name = ?, location = ?, rent = ?, room_type = ?, amenities = ?, availability = ?, image = ?
            WHERE id = ? AND owner_id = ?
        ''', (name, location, rent, room_type, amenities, availability, image_url, pg_id, session['user_id']))
        conn.commit()
        conn.close()
        flash('PG listing updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    conn.close()
    return render_template('edit_pg.html', pg=pg)

@app.route('/pg/<int:pg_id>')
def pg_detail(pg_id):
    conn = get_db_connection()
    pg = conn.execute('SELECT * FROM pg_listings WHERE id = ?', (pg_id,)).fetchone()
    conn.close()
    
    if not pg:
        flash('PG not found.', 'danger')
        return redirect(url_for('index'))
        
    return render_template('pg_detail.html', pg=pg)

@app.route('/book/<int:pg_id>', methods=['POST'])
@login_required
def book_pg(pg_id):
    if session.get('role') != 'student':
        flash('Only students can book PGs.', 'danger')
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    # Check if already booked
    existing = conn.execute('SELECT * FROM bookings WHERE user_id = ? AND pg_id = ?', 
                            (session['user_id'], pg_id)).fetchone()
    if existing:
        flash('You have already sent a booking request for this PG.', 'warning')
    else:
        conn.execute('INSERT INTO bookings (user_id, pg_id) VALUES (?, ?)', 
                     (session['user_id'], pg_id))
        conn.commit()
        flash('Booking request sent successfully!', 'success')
        
    conn.close()
    return redirect(url_for('student_dashboard'))

@app.route('/admin/booking/<int:booking_id>/<action>')
@login_required
def manage_booking(booking_id, action):
    if session.get('role') != 'admin':
        return redirect(url_for('index'))
        
    if action not in ['Approved', 'Rejected']:
        return redirect(url_for('admin_dashboard'))
        
    conn = get_db_connection()
    # Verify the owner owns the PG for this booking
    booking = conn.execute('''
        SELECT b.id FROM bookings b
        JOIN pg_listings p ON b.pg_id = p.id
        WHERE b.id = ? AND p.owner_id = ?
    ''', (booking_id, session['user_id'])).fetchone()
    
    if booking:
        conn.execute('UPDATE bookings SET status = ? WHERE id = ?', (action, booking_id))
        conn.commit()
        flash(f'Booking request {action}.', 'success')
    else:
        flash('Invalid action or unauthorized.', 'danger')
        
    conn.close()
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
