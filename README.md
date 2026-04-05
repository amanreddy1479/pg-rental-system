# Web-Based Rental PG Accommodation System for Students

## Project Overview
This project is a centralized web platform that helps students find and book PG accommodations easily. It replaces traditional methods like brokers, social media, and physical visits by providing verified, structured, and comparable information.

## Tech Stack Used
* **Frontend**: HTML5, CSS3 (Vanilla, custom styling), JavaScript
* **Backend**: Python (Flask framework)
* **Database**: SQLite (Uses standard SQL queries compatible with MySQL/PostgreSQL schema provided).

---

## Output Requirements Satisfaction
1. **Full working code**: Generated across `app.py`, `templates/`, and `database/`.
2. **Proper comments**: Included in the Python logic.
3. **Step-by-step explanation**: See section below.
4. **Database setup SQL queries**: Provided in `database/schema.sql` and initialized automatically via `database/db.py`.
5. **How to run locally**: See instructions below.
6. **Keep code simple**: Used standard Flask routing, SQLite without heavy ORMs (perfect for vivas), and clean HTML/CSS.

---

## 🚀 How to Run the Project Locally

**Step 1: Install Python Dependencies**
Ensure you have Python installed. Open your terminal in the project folder and install the required packages:
```bash
pip install -r requirements.txt
```

**Step 2: Start the Application**
Run the Flask server:
```bash
python app.py
```

**Step 3: Access the Platform**
Open your web browser and go to:
[http://127.0.0.1:5000](http://127.0.0.1:5000)

*(Note: The database `app.db` will be initialized automatically on the first run using the `database/schema.sql` script.)*

---

## 📌 Step-by-Step Explanation of Code Logic

### 1. Database Schema (`schema.sql`)
The database contains 3 core tables representing the UML relations:
* **Users Table**: Stores `student` and `admin` (PG owners). Passwords are encrypted utilizing Werkzeug hashing.
* **PG_Listings Table**: Stores the details of PGs. Linked to `Users` via foreign key `owner_id`.
* **Bookings Table**: Links `Users` (student) and `PG_Listings`. Tracks status as Pending, Approved, or Rejected.

### 2. Application Logic (`app.py`)
Provides the core MVC controller logic:
* **Authentication**: `/register` and `/login` routes handle user registration and login. They verify roles, hash passwords, and store user info in a secure `session`.
* **Admin Module**: Owners use `/admin/dashboard` to view their added properties and approve/reject bookings. The `/admin/add_pg` route inserts a new listing.
* **Student Module**: Students use `/student/dashboard` to search PGs. They can filter dynamically via SQL queries by `location` and `max_rent`.
* **Booking System**: When a student clicks "Send Booking Request", the `/book/<pg_id>` route validates and inserts a record into the `bookings` table. Admins can update this record status via the `/admin/booking/<int:booking_id>/<action>` route.

### 3. Frontend Views (`templates/` and `static/`)
* Pages are built dynamically using `Jinja2`.
* Contains a unified layout (`base.html`) providing the Navbar and CSS styling structure.
* UI is beautifully styled via `static/css/style.css` to be responsive and premium-looking without needing complicated frameworks.

---

## 🎯 Bonus Features Included
* **Responsive UI:** CSS contains native flexbox and grid layouts that adapt dynamically to different screen layouts.
* **Role-Based Dashboards:** Separate smart dashboards for Admins and Students with restricted access.
* **Security & Validations:** Form inputs are validated, duplicate bookings are prevented, password security implemented.
* **Flash Event Messages:** Beautiful alert popups gracefully indicating success or error workflows.
