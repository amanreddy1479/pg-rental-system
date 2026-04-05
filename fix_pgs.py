import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')

def update_pgs():
    conn = sqlite3.connect(db_path)
    
    # 1. Cap rent at 12000
    conn.execute('UPDATE pg_listings SET rent = 12000 WHERE rent > 12000')
    
    # 2. Change pics for Green Leaf Hostel and Banjara Hills Comforts
    img1 = "https://images.unsplash.com/photo-1554995207-c18c203602cb?auto=format&fit=crop&w=800&q=80"
    img2 = "https://images.unsplash.com/photo-1540518614846-7eded433c457?auto=format&fit=crop&w=800&q=80"
    
    conn.execute('UPDATE pg_listings SET image = ? WHERE name LIKE "%Green Leaf%"', (img1,))
    conn.execute('UPDATE pg_listings SET image = ? WHERE name LIKE "%Banjara%"', (img2,))
    
    conn.commit()
    conn.close()
    print("Rent capped and images updated successfully!")

if __name__ == "__main__":
    update_pgs()
