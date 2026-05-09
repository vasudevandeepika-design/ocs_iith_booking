"""
seed_data.py — Pre-populate the database with admin user and all IITH rooms
"""

from database import db, User, Block, Room


ROOM_DATA = {
    "A Block": [
        ("A-Class Room 320", 80), ("A-AUDITORIUM", 289), ("A-Class Room 111", 70),
        ("A-Class Room 112", 80), ("A-Class Room 114", 36), ("A-Class Room 117", 84),
        ("A-Class Room 118", 84), ("A-Class Room 119", 108), ("A-Class Room 220", 40),
        ("A-Class Room 221", 120), ("A-LH-1", 184), ("A-LH-2", 184),
    ],
    "BT/BM Block": [
        ("BT/BM-009", 24), ("BT/BM-010", 24), ("BT/BM-118", 60),
    ],
    "C Block": [
        ("C-LH-10", 68), ("C-LH-2", 138), ("C-LH-3", 100), ("C-LH-4", 60),
        ("C-LH-5", 60), ("C-LH-6", 60), ("C-LH-7", 70), ("C-LH-9", 66),
    ],
    "CSE Block": [
        ("CSE-LH-01", 70), ("CSE-LH-02", 70), ("CSE-LH-03", 70),
    ],
    "CY Block": [
        ("CY-LH-1", 30), ("CY-LH-2", 40), ("CY-LH-3", 90),
    ],
    "EE Block": [
        ("EE-004 (GF)", 80), ("EE-20 (SF)", 60),
    ],
    "LHC": [
        ("LHC-01", 72), ("LHC-02", 72), ("LHC-03", 120), ("LHC-04", 200),
        ("LHC-05", 800), ("LHC-06", 320), ("LHC-07", 200), ("LHC-08", 120),
        ("LHC-09", 72), ("LHC-10", 72), ("LHC-11", 120), ("LHC-12", 200),
        ("LHC-13", 320), ("LHC-14", 200), ("LHC-15", 120),
    ],
    "MA Block": [
        ("MA-01", 56), ("MA-02", 56), ("MA-114", 30),
    ],
    "MSME Block": [
        ("MSME-LH-1", 36), ("MSME-LH-2", 60), ("MSME-LH-3", 106),
    ],
    "PH Block": [
        ("PH-1", 80), ("PH-2", 60), ("PH-3", 50),
    ],
}


def seed_all():
    # ── Admin user ──
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", full_name="OCS Admin", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        print("[SEED] Admin user created  →  username: admin | password: admin123")

    # ── Demo core member ──
    if not User.query.filter_by(username="deepika").first():
        member = User(username="deepika", full_name="Deepika V", role="core_member")
        member.set_password("deepika123")
        db.session.add(member)
        print("[SEED] Core member created →  username: deepika | password: deepika123")

    # ── Blocks and rooms ──
    for block_name, rooms in ROOM_DATA.items():
        block = Block.query.filter_by(name=block_name).first()
        if not block:
            block = Block(name=block_name)
            db.session.add(block)
            db.session.flush()  # get block.id before commit

        for room_number, capacity in rooms:
            if not Room.query.filter_by(block_id=block.id, room_number=room_number).first():
                db.session.add(Room(block_id=block.id, room_number=room_number,
                                    capacity=capacity))

    db.session.commit()
    print("[SEED] All blocks and rooms loaded successfully.")
