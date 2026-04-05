import sqlite3
import os
from werkzeug.security import generate_password_hash
from database.db import init_db

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')

def seed_data():
    conn = sqlite3.connect(db_path)
    
    # Initialize schema natively
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database', 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    
    # 1. Create Admins
    admin_pw = generate_password_hash("admin123")
    conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', ('Admin Bob', 'admin@example.com', admin_pw, 'admin'))
    
    # 2. Create Students
    student_pw = generate_password_hash("student123")
    conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', ('Student Alice', 'alice@example.com', student_pw, 'student'))
    conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', ('Student Charlie', 'charlie@example.com', student_pw, 'student'))
    
    # Get Admin ID
    admin_id = conn.execute('SELECT id FROM users WHERE email = ?', ('admin@example.com',)).fetchone()[0]
    student_id = conn.execute('SELECT id FROM users WHERE email = ?', ('alice@example.com',)).fetchone()[0]

    # 3. Create PG Listings
    pgs = [
        (admin_id, "Sunrise PG", "Koramangala, Bangalore", 8000, "Single", "WiFi, AC, Food", 1),
        (admin_id, "Green Leaf Hostel", "HSR Layout, Bangalore", 6500, "Double", "WiFi, Laundry, Meals", 1),
        (admin_id, "Paradise Stay", "Indiranagar, Bangalore", 10000, "Single", "WiFi, AC, TV, Gym", 1),
        (admin_id, "Student Cove", "Whitefield, Bangalore", 5000, "Triple", "WiFi, Food", 1),
        (admin_id, "City Center PG", "MG Road, Bangalore", 12000, "Single", "WiFi, AC, Meals, Gym, Laundry", 0)
    ]
    
    for pg in pgs:
        conn.execute('INSERT INTO pg_listings (owner_id, name, location, rent, room_type, amenities, availability) VALUES (?, ?, ?, ?, ?, ?, ?)', pg)
        
    # 4. Create Bookings
    # Get PG IDs
    pg1_id = conn.execute('SELECT id FROM pg_listings WHERE name = ?', ('Sunrise PG',)).fetchone()[0]
    pg2_id = conn.execute('SELECT id FROM pg_listings WHERE name = ?', ('Green Leaf Hostel',)).fetchone()[0]
    
    conn.execute('INSERT INTO bookings (user_id, pg_id, status) VALUES (?, ?, ?)', (student_id, pg1_id, 'Pending'))
    conn.execute('INSERT INTO bookings (user_id, pg_id, status) VALUES (?, ?, ?)', (student_id, pg2_id, 'Approved'))
    
    conn.commit()
    conn.close()
    
    print("Database seeded successfully with dummy data!")
    print("Admin login: admin@example.com / admin123")
    print("Student login: alice@example.com / student123")

if __name__ == "__main__":
    seed_data()
