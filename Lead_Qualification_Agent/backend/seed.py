"""
seed.py — Database seeder for the AI Lead Nurturing Agent.

Creates 20 realistic Indian leads to simulate pre-existing institute leads.
Run this script once to populate the database before starting the server.

Usage:
    cd backend
    python seed.py
"""

import sys
import os

# Allow imports from the app package
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, SessionLocal, create_tables
from app.models.lead import Lead

LEADS_DATA = [
    {"full_name": "Rahul Sharma",       "email": "rahul.sharma@gmail.com",      "mobile_number": "9876543210", "lead_source": "Meta Ads"},
    {"full_name": "Priya Patel",        "email": "priya.patel@yahoo.com",       "mobile_number": "9823456781", "lead_source": "Google Ads"},
    {"full_name": "Amit Verma",         "email": "amit.verma92@gmail.com",      "mobile_number": "9765432198", "lead_source": "Website Form"},
    {"full_name": "Sneha Reddy",        "email": "sneha.reddy@hotmail.com",     "mobile_number": "9654321987", "lead_source": "WhatsApp Inquiry"},
    {"full_name": "Rohit Gupta",        "email": "rohit.gupta@gmail.com",       "mobile_number": "9543219876", "lead_source": "Phone Inquiry"},
    {"full_name": "Kavya Nair",         "email": "kavya.nair2001@gmail.com",    "mobile_number": "9432198765", "lead_source": "Meta Ads"},
    {"full_name": "Suresh Iyer",        "email": "suresh.iyer@gmail.com",       "mobile_number": "9321987654", "lead_source": "Google Ads"},
    {"full_name": "Anjali Singh",       "email": "anjali.singh@outlook.com",    "mobile_number": "9219876543", "lead_source": "Website Form"},
    {"full_name": "Vikram Joshi",       "email": "vikram.joshi@gmail.com",      "mobile_number": "9198765432", "lead_source": "Meta Ads"},
    {"full_name": "Deepa Menon",        "email": "deepa.menon@gmail.com",       "mobile_number": "9087654321", "lead_source": "WhatsApp Inquiry"},
    {"full_name": "Karthik Rajan",      "email": "karthik.rajan@gmail.com",     "mobile_number": "8976543210", "lead_source": "Google Ads"},
    {"full_name": "Meera Pillai",       "email": "meera.pillai99@gmail.com",    "mobile_number": "8865432109", "lead_source": "Phone Inquiry"},
    {"full_name": "Sanjay Malhotra",    "email": "sanjay.malhotra@gmail.com",   "mobile_number": "8754321098", "lead_source": "Meta Ads"},
    {"full_name": "Divya Krishnan",     "email": "divya.krishnan@yahoo.in",     "mobile_number": "8643210987", "lead_source": "Website Form"},
    {"full_name": "Nikhil Bose",        "email": "nikhil.bose@gmail.com",       "mobile_number": "8532109876", "lead_source": "Google Ads"},
    {"full_name": "Pooja Agarwal",      "email": "pooja.agarwal@gmail.com",     "mobile_number": "8421098765", "lead_source": "Meta Ads"},
    {"full_name": "Arjun Mehta",        "email": "arjun.mehta@outlook.com",     "mobile_number": "8310987654", "lead_source": "WhatsApp Inquiry"},
    {"full_name": "Lakshmi Rao",        "email": "lakshmi.rao@gmail.com",       "mobile_number": "8209876543", "lead_source": "Phone Inquiry"},
    {"full_name": "Tushar Desai",       "email": "tushar.desai@gmail.com",      "mobile_number": "7898765432", "lead_source": "Google Ads"},
    {"full_name": "Shweta Choudhary",   "email": "shweta.choudhary@gmail.com",  "mobile_number": "7787654321", "lead_source": "Meta Ads"},
]


def seed_database() -> None:
    """Drop all tables, recreate them, and insert 20 seed leads."""
    print("[INIT] Creating database tables...")
    create_tables()

    db = SessionLocal()
    try:
        # Check if already seeded
        existing_count = db.query(Lead).count()
        if existing_count > 0:
            print(f"[WARN] Database already has {existing_count} leads. Skipping seed.")
            print("       To re-seed, delete 'digitaludaan.db' and run again.")
            return

        print("[SEED] Inserting 20 leads...")
        for data in LEADS_DATA:
            lead = Lead(**data)
            db.add(lead)

        db.commit()
        print(f"[OK] Successfully seeded {len(LEADS_DATA)} leads into the database!")
        print("\nSample leads:")
        for lead in db.query(Lead).limit(3).all():
            print(f"   [{lead.id}] {lead.full_name} — {lead.lead_source}")
        print("   ...")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
