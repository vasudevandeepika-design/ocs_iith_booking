# OCS IITH Room Booking System

**Submitted by:** Deepika V  
**Task:** Tech Cell Coordinator Selection – OCS IITH  
**Deadline:** 9th May, 11:59 PM

---

## Overview

A secure, web-based room booking system for the Office of Career Services (OCS), IIT Hyderabad. Built with Python and Flask, it allows only admin-created users to book rooms across all IITH blocks for placement-related activities.

---

## Tech Stack

| Layer       | Technology              |
|-------------|------------------------|
| Backend     | Python 3.10+, Flask    |
| Database    | SQLite (via SQLAlchemy)|
| Frontend    | HTML5, CSS3, Vanilla JS|
| Auth        | Session-based + Werkzeug password hashing |

No external frontend frameworks — kept lightweight and fast.

---

## Features Implemented

### Authentication & Access Control
- No self-registration — only admin can create accounts
- Secure password hashing (bcrypt via Werkzeug)
- Session-based login/logout
- Role-based access: `admin`, `core_member`, `viewer`
- Admin can activate/deactivate/delete user accounts

### Room Management
- All 54 rooms from the OCS task document pre-loaded across 10 blocks:
  - A Block, BT/BM Block, C Block, CSE Block, CY Block, EE Block, LHC, MA Block, MSME Block, PH Block
- Admin can add new blocks and rooms at any time (future-expansion ready)
- Admin can enable/disable individual rooms

### Booking Engine
- Books rooms by: date, start time, end time, purpose, participant count
- Live AJAX room search — shows only rooms that:
  - belong to the selected block
  - have capacity ≥ expected participants
  - are not already booked in the selected time slot
- Prevents double-booking (overlap detection in SQL query)
- Validates: end time > start time, date not in past, purpose is OA/Interview/PPT
- Users can cancel their own bookings; admin can cancel any booking

### Admin Dashboard
- View all bookings across all users
- Manage users (create, activate, deactivate, delete)
- Manage rooms (add, toggle availability)

---

## How to Run

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/ocs-iith-booking
cd ocs-iith-booking

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app (database + seed data created automatically)
python app.py

# 4. Open in browser
http://127.0.0.1:5000
```

### Default Login Credentials

| Role        | Username | Password    |
|-------------|----------|-------------|
| Admin       | admin    | admin123    |
| Core Member | deepika  | deepika123  |

> ⚠️ Change these passwords immediately in production.

---

## Project Structure

```
ocs_booking/
├── app.py           # Main Flask app + all routes
├── database.py      # SQLAlchemy models (User, Block, Room, Booking)
├── auth.py          # Login & admin decorators
├── seed_data.py     # Pre-loads all rooms + default users
├── requirements.txt
└── templates/
    ├── base.html        # Shared layout + navigation
    ├── login.html       # Login page
    ├── dashboard.html   # Home dashboard with stats
    ├── book_room.html   # Booking form with live room fetch
    ├── my_bookings.html # Booking history + cancel
    ├── admin_users.html # User management
    └── admin_rooms.html # Room management
```

---

## Database Schema

```
Users      → id, username, full_name, password_hash, role, is_active
Blocks     → id, name
Rooms      → id, block_id (FK), room_number, capacity, is_available, notes
Bookings   → id, user_id (FK), room_id (FK), booking_date, start_time,
             end_time, purpose, participants, status
```

---

## Assumptions Made

1. A "viewer" role user can log in and view bookings but cannot book rooms (can be enforced by checking role in the book route — partial stub included).
2. SQLite is used for simplicity; can be swapped to PostgreSQL/MySQL with one config change.
3. All 54 rooms from the task document are pre-loaded; the system is designed so more can be added via the admin panel.
4. Booking conflicts are detected by checking if any confirmed booking for the same room has an overlapping time on the same date.
5. No email notifications yet — listed as a future enhancement in the task document.

---

## Future Enhancements (from task document)

- [ ] Approval workflow for sensitive bookings
- [ ] Calendar view for room schedules
- [ ] Email notifications on booking confirmation
- [ ] Booking analytics and usage reports
- [ ] Exportable daily/weekly schedules
- [ ] Bulk import of rooms via CSV

---

*Built with ❤️ for OCS IITH Tech Cell selection process.*
