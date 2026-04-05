import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')

def add_more_pgs():
    conn = sqlite3.connect(db_path)
    
    # Grab the default admin ID to be the owner of these new listings
    admin = conn.execute('SELECT id FROM users WHERE role="admin" LIMIT 1').fetchone()
    if not admin:
        print("Error: No admin found to own these PGs.")
        return
    
    admin_id = admin[0]
    
    # Mock data for Hyderabad
    hyderabad_pgs = [
        (admin_id, "Tech Stay PG", "Gachibowli, Hyderabad", 9000, "Double", "WiFi, AC, Laundry, Meals", 1),
        (admin_id, "Hi-Tech Hostel", "HITEC City, Hyderabad", 15000, "Single", "WiFi, AC, TV, Fridge, Gym", 1),
        (admin_id, "Banjara Hills Comforts", "Banjara Hills, Hyderabad", 18000, "Single", "WiFi, AC, Balcony", 1),
        (admin_id, "Cyberabad Student Living", "Madhapur, Hyderabad", 7500, "Triple", "WiFi, Meals", 1),
        (admin_id, "Jubilee Luxe Stay", "Jubilee Hills, Hyderabad", 25000, "Single", "WiFi, AC, Meals, Gym, Pool", 0),
        (admin_id, "Kukatpally PG", "Kukatpally, Hyderabad", 6000, "Double", "WiFi, Food", 1)
    ]
    
    for pg in hyderabad_pgs:
        conn.execute('INSERT INTO pg_listings (owner_id, name, location, rent, room_type, amenities, availability) VALUES (?, ?, ?, ?, ?, ?, ?)', pg)
        
    conn.commit()
    conn.close()
    
    print("Added Hyderabad PG listings successfully!")

if __name__ == "__main__":
    add_more_pgs()
