import sqlite3
import os
from werkzeug.security import generate_password_hash

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')

def create_admin():
    print("--- Initialize First Admin/PG Owner ---")
    name = input("Enter Name: ")
    email = input("Enter Email: ")
    password = input("Enter Password: ")
    
    if not (name and email and password):
        print("All fields are required!")
        return

    conn = sqlite3.connect(db_path)
    # Check if exists
    existing = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if existing:
        print("Error: Email already exists!")
    else:
        hashed_password = generate_password_hash(password)
        conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                     (name, email, hashed_password, 'admin'))
        conn.commit()
        print(f"Success! Admin '{name}' created successfully.")
    
    conn.close()

if __name__ == '__main__':
    create_admin()
