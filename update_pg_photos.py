import sqlite3
import os

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.db')

def update_photos():
    conn = sqlite3.connect(db_path)
    
    # Get all PG IDs
    pgs = conn.execute('SELECT id FROM pg_listings').fetchall()
    
    # Exquisite interior stock photos
    photos = [
        "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1502672260266-1c1e52504434?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1536376072261-38c75010e6c9?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1505691938895-1758d7feb511?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1493809842364-78817add7ffb?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1522771731478-4a5eb23b53ac?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1501183638710-841dd1904471?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1518780664697-55e3ad937233?auto=format&fit=crop&w=800&q=80"
    ]
    
    for i, pg in enumerate(pgs):
        photo_url = photos[i % len(photos)]
        conn.execute('UPDATE pg_listings SET image = ? WHERE id = ?', (photo_url, pg[0]))
        
    conn.commit()
    conn.close()
    print("Successfully updated all PGs with unique photos!")

if __name__ == "__main__":
    update_photos()
