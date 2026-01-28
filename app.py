# app.py - corrected version
import streamlit as st
import sqlite3
import base64
import hashlib
import os
import random
import string
import time
import re
import urllib.parse
from datetime import datetime, timedelta
from PIL import Image

# ---------------- BASIC SETTINGS ----------------
# ---------------- BASIC SETTINGS ----------------
st.set_page_config(page_title="Smart Road Interface", layout="wide")

DB_NAME = "office_users.db"

# ================= GOVERNMENT UI LAYER =================
# (STEP 1 – ADD THIS HERE)

GOV_COLORS = {
    "primary": "#1e3a8a",
    "secondary": "#0891b2",
    "success": "#059669",
    "warning": "#d97706",
    "danger": "#dc2626",
    "light": "#f8fafc",
    "dark": "#1e293b",
    "gold": "#f59e0b",
}

def apply_government_ui():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    * {{
        font-family: 'Inter', sans-serif;
    }}

    .stApp {{
        background-color: {GOV_COLORS['light']};
    }}

    #MainMenu, footer, header {{
        visibility: hidden;
    }}

    .gov-header {{
        background: linear-gradient(135deg, {GOV_COLORS['primary']}, {GOV_COLORS['secondary']});
        padding: 1.2rem 2rem;
        border-bottom: 4px solid {GOV_COLORS['gold']};
        margin-bottom: 1.5rem;
    }}

    .gov-title h1 {{
        color: white;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
    }}

    .gov-title p {{
        color: rgba(255,255,255,0.9);
        margin: 0;
        font-size: 0.9rem;
    }}

    .card {{
        background: white;
        border-radius: 14px;
        padding: 1.8rem;
        box-shadow: 0 8px 30px rgba(0,0,0,0.12);
        border-left: 4px solid {GOV_COLORS['primary']};
    }}

    .stButton > button {{
        background: linear-gradient(135deg, {GOV_COLORS['primary']}, {GOV_COLORS['secondary']});
        color: white;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1.4rem;
        border: none;
    }}

    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(30,58,138,0.35);
    }}

    .stTextInput input,
    .stSelectbox select,
    textarea {{
        border-radius: 8px;
        border: 2px solid #e2e8f0;
    }}
    </style>
    """, unsafe_allow_html=True)

def render_government_header(badge=None):
    st.markdown(f"""
    <div class="gov-header">
        <div class="gov-title">
            <h1>Smart Road Vision Yojana</h1>
            <p>Government of Telangana</p>
            {f"<span>{badge}</span>" if badge else ""}
        </div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- TELANGANA DISTRICTS AND MANDALS ----------------
TELANGANA_DATA = {
    "Adilabad": [
        "Adilabad", "Asifabad", "Boath", "Chennur", "Gadiguda", "Ichoda",
        "Jainad", "Kagaznagar", "Khanapur", "Laxmanchanda", "Mudhole",
        "Neradigonda", "Nirmal", "Sirpur", "Tamsi", "Utnur"
    ],
    "Bhadradri Kothagudem": [
        "Aswapuram", "Bhadrachalam", "Burgampadu", "Chandrugonda",
        "Dummugudem", "Julurpad", "Karakagudem", "Kothagudem",
        "Laxmidevipalli", "Manuguru", "Mulakalapalli", "Palwancha",
        "Tekulapalli", "Yellandu"
    ],
    "Hanumakonda": [
        "Bheemadevarpalli", "Chandrugonda", "Damera", "Dharmasagar",
        "Elkathurthi", "Gudur", "Hanumakonda", "Inavolu", "Kamalapur",
        "Khazipet", "Narsampet", "Parkal", "Shayampet", "Thorrur",
        "Velair", "Wardhannapet"
    ],
    "Hyderabad": [
        "Amberpet", "Ameerpet", "Asif Nagar", "Bahadurpura", "Bandlaguda",
        "Charminar", "Golconda", "Himayatnagar", "Jubilee Hills",
        "Khairatabad", "Lakdikapul", "Malakpet", "Marredpally",
        "Musheerabad", "Nampally", "Old City", "Saidabad", "Secunderabad",
        "Shaikpet", "Tirumalgiri", "Yousufguda"
    ],
    "Jagtial": [
        "Beerpur", "Dharmapuri", "Gollapalli", "Ibrahimpatnam", "Jagtial",
        "Kataram", "Kodimial", "Korutla", "Mallapur", "Mallial",
        "Medipalli", "Metpalli", "Raikal", "Sarangapur", "Velgatoor"
    ],
    "Jangaon": [
        "Bachannapet", "Devaruppula", "Ghanpur (Station)",
        "Ghanpur (Mulug)", "Jangaon", "Lingalaghanpur", "Narmetta",
        "Palakurthi", "Raghunathpalli", "Tharigoppula", "Zaffergadh"
    ],
    "Jayashankar Bhupalpally": [
        "Bhupalpally", "Chityal", "Ghanpur", "Kataram", "Mahadevpur",
        "Mancherial", "Mulug", "Palakurthi", "Regonda",
        "Tekumatla", "Thorrur"
    ],
    "Jogulamba Gadwal": [
        "Alampur", "Dharur", "Gadwal", "Ieeja", "Itikyal", "Kaloor",
        "Maddur", "Manopad", "Rajoli", "Undavelli", "Waddepalle"
    ],
    "Kamareddy": [
        "Banswada", "Bichkunda", "Birkoor", "Domakonda", "Gandhari",
        "Jukkal", "Kamareddy", "Lingampet", "Machareddy", "Madnoor",
        "Narsingi", "Nizamsagar", "Pitlam", "Rajampet", "Ramareddy",
        "Sadashivnagar", "Tadwai", "Yellareddy"
    ],
    "Karimnagar": [
        "Bejjanki", "Chandurthi", "Chigurumamidi", "Dharmaram", "Eligaid",
        "Gangadhara", "Ganneruvaram", "Huzurabad", "Jammikunta",
        "Julapalli", "Kamalapur", "Karimnagar", "Kathlapur",
        "Kodimial", "Konaraopet", "Koratla", "Mahadevpur", "Mallapur",
        "Mallial", "Manakondur", "Medipalli", "Metpalli", "Mustabad",
        "Odela", "Peddapalli", "Pegadapalli", "Raikal", "Ramadugu",
        "Saidapur", "Sarangapur", "Shankarapatnam", "Sircilla",
        "Sultanabad", "Thimmapur", "Vemulawada", "Yellareddy"
    ],
    "Khammam": [
        "Aswaraopeta", "Bayyaram", "Bhadrachalam", "Bonakal", "Chandrugonda",
        "Cherla", "Chintakani", "Dammapeta", "Dummugudem", "Gundala",
        "Julurpad", "Kallur", "Kamepalli", "Khammam (Rural)",
        "Khammam (Urban)", "Konijerla", "Kothagudem", "Kukunoor",
        "Madhira", "Manuguru", "Mudigonda", "Mulakalapalli",
        "Nelakondapalli", "Palwancha", "Penuballi", "Sathupalli",
        "Singareni", "Tekulapalli", "Thallada", "Vararamachandrapuram",
        "Venkatapuram", "Vijayapuri South", "Wyra", "Yellandu"
    ],
    "Kumuram Bheem Asifabad": [
        "Asifabad", "Bejjur", "Chennur", "Dahegaon", "Gadiguda", "Jainad",
        "Kerameri", "Kouthala", "Lingapur", "Penchikalpet", "Rebbana",
        "Sirpur", "Tiryani", "Wankdi"
    ],
    "Mahabubabad": [
        "Bayyaram", "Chandrugonda", "Dornakal", "Gangaram", "Garla",
        "Gudur", "Kesamudram", "Kothagudem", "Kuravi", "Mahabubabad",
        "Maripeda", "Narsimhulapet", "Peddavangara", "Thorrur",
        "Vararamachandrapuram", "Venkatapuram"
    ],
    "Mahabubnagar": [
        "Achampet", "Addakal", "Alampur", "Amangal", "Amrabad",
        "Atmakur", "Balanagar", "Balmoor", "Bhoothpur", "Bijinapalle",
        "Chinnachintakunta", "Devarakadra", "Dhanwada", "Dharur",
        "Farooqnagar", "Gadwal", "Gattu", "Ghanpur", "Hanwada",
        "Ieeja", "Itikyal", "Jadcherla", "Jawalgera", "Kalwakurthy",
        "Keshampet", "Kodair", "Kodangal", "Koilkonda", "Kolhar",
        "Kollapur", "Kothakota", "Kothur", "Lingal", "Madgul",
        "Madnoor", "Mahabubnagar", "Makthal", "Manopad", "Marikal",
        "Marriguda", "Midjil", "Nagarkurnool", "Nakrekal", "Narayanpet",
        "Narwa", "Nawabpet", "Nossam", "Pangal", "Pebbair",
        "Peddakothapalle", "Peddamandadi", "Rajoli", "Revally",
        "Shadnagar", "Tadoor", "Talakondapalle", "Telkapalle",
        "Thimmajipet", "Uppununthala", "Vangoor", "Veepangandla",
        "Waddepalle", "Wanaparthy", "Weepangandla", "Yadagirigutta"
    ],
    "Mancherial": [
        "Bellampalli", "Bheemaram", "Chennur", "Hajipur", "Jannaram",
        "Kagaznagar", "Kothapalli", "Luxettipet", "Mancherial",
        "Mandamarri", "Nennel", "Tandur"
    ],
    "Medak": [
        "Alladurg", "Andole", "Chegunta", "Chilpched", "Dubbak",
        "Gajwel", "Havelighanpur", "Jharasangam", "Jinnaram", "Kallakal",
        "Kowdipalli", "Kulcharam", "Manoor", "Medak", "Mulugu",
        "Narayanakhed", "Narsapur", "Nizampet", "Papannapet",
        "Patancheru", "Ramayampet", "Regode", "Sangareddy",
        "Shankarampet (A)", "Shankarampet (R)", "Siddipet",
        "Tekmal", "Toopran", "Wargal", "Yeldurthy", "Zaheerabad"
    ],
    "Medchal–Malkajgiri": [
        "Alwal", "Bachupally", "Balanagar", "Dundigal Gandimaisamma",
        "Ghatkesar", "Kapra", "Keesara", "Kukatpally", "Malkajgiri",
        "Medchal", "Mudchintalapalli", "Quthbullapur", "Shamirpet",
        "Uppal"
    ],
    "Mulugu": [
        "Eturnagaram", "Govindaraopet", "Kataram", "Mulugu",
        "Tadvai", "Venkatapur", "Wazeed"
    ],
    "Nagarkurnool": [
        "Achampet", "Amrabad", "Balmoor", "Bijinapalle", "Bomraspet",
        "Dhanwada", "Gadwal", "Kalwakurthy", "Kodair", "Kodangal",
        "Kolhar", "Kollapur", "Kothakota", "Lingal", "Madgul",
        "Nagarkurnool", "Narayanpet", "Nawabpet", "Pangal",
        "Peddakothapalle", "Telkapalle", "Thimaajipet",
        "Uppununthala", "Vangoor", "Wanaparthy"
    ],
    "Nalgonda": [
        "Adavidevulapalli", "Anumula", "Bhongir", "Bibinagar",
        "Bommalaramaram", "Chandampet", "Chandur", "Chintapalli",
        "Chityal", "Choutuppal", "Devarakonda", "Gundala",
        "Gundlapalli", "Gurrampode", "Huzurnagar",
        "Jaji Reddi Gudem", "Kangal", "Kattangoor", "Kethepalli",
        "Konda Mallepalli", "Kondamallepalli", "Madugulapalli",
        "Miryalaguda", "Mothkur", "Mundlapalli", "Munugode",
        "Nakrekal", "Nalgonda", "Nampalli", "Narayanapur",
        "Narketpalli", "Neredcherla", "Nidamanuru",
        "Pedda Adiserlapalli", "Peddavoora", "Rajapet", "Ramannapeta",
        "Sali Gouraram", "Suryapet", "Thipparthi", "Thungathurthi",
        "Tripuraram", "Vemulapalli", "Yadagirigutta"
    ],
    "Narayanpet": [
        "Damaragidda", "Kosgi", "Krishna", "Maddur", "Makthal",
        "Narayanpet", "Utkoor"
    ],
    "Nirmal": [
        "Basar", "Chandur", "Dilawarpur", "Kaddam", "Khanapur",
        "Laxmanchanda", "Lokeswaram", "Mamda", "Mudhole",
        "Nirmal", "Sarangapur", "Soan", "Tanoor", "Vani"
    ],
    "Nizamabad": [
        "Armoor", "Balkonda", "Banswada", "Bichkunda", "Birkoor",
        "Bodhan", "Dharpalli", "Dichpalli", "Domakonda", "Gandhari",
        "Indalwai", "Jakranpalli", "Jukkal", "Kamareddy",
        "Kandhar", "Lingampet"
    ],
    "Peddapalli": [
        "Peddapalli", "Manthani", "Ramagundam", "Kamanpur", "Palakurthi"
    ],
    "Rajanna Sircilla": [
        "Sircilla", "Vemulawada", "Ellanthakunta", "Gambhiraopet"
    ],
    "Ranga Reddy": [
        "Chevella", "Shamshabad", "Ibrahimpatnam",
        "Maheswaram", "Rajendranagar", "Serilingampally", "Shankarpally"
    ],
    "Sangareddy District": [
        "Sangareddy", "Sadasivpet", "Patancheru", "Narayankhed","Ameenpur"
    ],
    "Siddipet District": [
        "Siddipet", "Dubbak", "Husnabad", "Chinnakodur", "Cherial"
    ],
    "Suryapet": [
        "Suryapet", "Kodad", "Huzurnagar", "Tirumalagiri", "Maddirala"
    ],
    "Vikarabad": [
        "Vikarabad", "Tandur", "Parigi", "Pudur", "Marpally"
    ],
    "Wanaparthy": [
        "Wanaparthy", "Pebbair", "Gopalpet", "Kothakota", "Pangal"
    ],
    "Warangal": [
        "Warangal", "Wardhannapet", "Dharmasagar", "Kazipet"
    ],
    "Yadadri Bhuvanagiri": [
        "Bhuvanagiri", "Bhongir", "Yadagirigutta", "Mothkur", "Rajapet"
    ],
}

# ---------------- UTILITY: PASSWORD HASHING & EMAIL NORMALIZATION ----------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def normalize_email(email: str) -> str:
    return email.strip().lower()

# ---------------- DATABASE FUNCTIONS ----------------
def init_db():
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS office_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                district TEXT,
                mandal TEXT,
                password_hash TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS citizen_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                father_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                mobile TEXT NOT NULL,
                district TEXT NOT NULL,
                mandal TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS district_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                district TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                citizen_name TEXT NOT NULL,
                mobile TEXT NOT NULL,
                district TEXT NOT NULL,
                mandal TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT NOT NULL,
                severity INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                escalated_to_district INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS contractors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contractor_name TEXT NOT NULL,
                firm_name TEXT,
                mobile TEXT,
                email TEXT,
                district TEXT,
                mandal TEXT,
                address TEXT
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS roads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                road_name TEXT NOT NULL,
                place_name TEXT NOT NULL,
                district TEXT NOT NULL,
                mandal TEXT NOT NULL,
                contractor_id INTEGER,
                budget REAL,
                build_year INTEGER,
                last_repair_year INTEGER,
                notes TEXT
            )
            """
        )

        # migration: ensure district & mandal exist on office_users
        cur.execute("PRAGMA table_info(office_users)")
        cols = [row[1] for row in cur.fetchall()]
        if "district" not in cols:
            cur.execute("ALTER TABLE office_users ADD COLUMN district TEXT")
        if "mandal" not in cols:
            cur.execute("ALTER TABLE office_users ADD COLUMN mandal TEXT")

# ----- OFFICE HELPERS -----
def office_email_exists(email: str) -> bool:
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT 1 FROM office_users WHERE email = ?", (email,))
        row = cur.fetchone()
    return row is not None

def create_office_user(name: str, email: str, district: str, mandal: str, password: str):
    email = normalize_email(email)

    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT 1 FROM office_users WHERE email = ?", (email,))
        if cur.fetchone():
            return False, "An office account with this email already exists."

    try:
        with sqlite3.connect(DB_NAME) as con:
            cur = con.cursor()
            cur.execute(
                """
                INSERT INTO office_users (name, email, district, mandal, password_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, email, district, mandal, hash_password(password)),
            )
            con.commit()
        return True, "Office account created successfully!"
    except sqlite3.IntegrityError as e:
        return False, f"Database error while creating office user: {e}"

def validate_office_login(email: str, password: str) -> bool:
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT password_hash FROM office_users WHERE email = ?", (email,))
        row = cur.fetchone()
    if not row:
        return False
    return row[0] == hash_password(password)

def get_office_user(email: str):
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            "SELECT name, district, mandal, email FROM office_users WHERE email = ?",
            (email,),
        )
        row = cur.fetchone()
    return row  # (name, district, mandal, email)

# ----- CITIZEN HELPERS -----
def citizen_email_exists(email: str) -> bool:
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT 1 FROM citizen_users WHERE email = ?", (email,))
        row = cur.fetchone()
    return row is not None

def create_citizen_user(
    name: str,
    father_name: str,
    email: str,
    mobile: str,
    district: str,
    mandal: str,
    password: str,
):
    email = normalize_email(email)
    if citizen_email_exists(email):
        return False, "A citizen account with this email already exists."

    try:
        with sqlite3.connect(DB_NAME) as con:
            cur = con.cursor()
            cur.execute(
                """
                INSERT INTO citizen_users
                (name, father_name, email, mobile, district, mandal, password_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (name, father_name, email, mobile, district, mandal, hash_password(password)),
            )
            con.commit()
        return True, "Citizen account created successfully!"
    except sqlite3.IntegrityError as e:
        return False, f"Database error while creating citizen user: {e}"

def validate_citizen_login(email: str, password: str) -> bool:
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT password_hash FROM citizen_users WHERE email = ?", (email,))
        row = cur.fetchone()
    if not row:
        return False
    return row[0] == hash_password(password)

def get_citizen_user(email: str):
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            "SELECT name, district, mandal, email, mobile FROM citizen_users WHERE email = ?",
            (email,),
        )
        row = cur.fetchone()
    return row  # (name, district, mandal, email, mobile)

# ----- DISTRICT HELPERS -----
def district_email_exists(email: str) -> bool:
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT 1 FROM district_users WHERE email = ?", (email,))
        row = cur.fetchone()
    return row is not None

def create_district_user(name: str, email: str, district: str, password: str):
    email = normalize_email(email)
    if district_email_exists(email):
        return False, "A district account with this email already exists."

    try:
        with sqlite3.connect(DB_NAME) as con:
            cur = con.cursor()
            cur.execute(
                "INSERT INTO district_users (name, email, district, password_hash) "
                "VALUES (?, ?, ?, ?)",
                (name, email, district, hash_password(password)),
            )
            con.commit()
        return True, "District account created successfully!"
    except sqlite3.IntegrityError as e:
        return False, f"Database error while creating district user: {e}"

def validate_district_login(email: str, password: str) -> bool:
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute("SELECT password_hash FROM district_users WHERE email = ?", (email,))
        row = cur.fetchone()
    if not row:
        return False
    return row[0] == hash_password(password)

def get_district_user(email: str):
    email = normalize_email(email)
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            "SELECT name, district, email FROM district_users WHERE email = ?",
            (email,),
        )
        row = cur.fetchone()
    return row  # (name, district, email)


# ----- COMPLAINT DB INSERT (from Citizen AI portal) -----
def add_complaint_to_db(
    citizen_name: str,
    mobile: str,
    district: str,
    mandal: str,
    location: str,
    description: str,
    severity_label: str,
    status: str = "Submitted",
):
    severity_map = {"Low": 1, "Medium": 2, "High": 3, "Critical": 3}
    sev_num = severity_map.get(severity_label, 1)

    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            INSERT INTO complaints
            (citizen_name, mobile, district, mandal, location, description,
             severity, status, escalated_to_district, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                citizen_name,
                mobile,
                district,
                mandal,
                location,
                description,
                sev_num,
                status,
                datetime.now().isoformat(),
            ),
        )
        con.commit()

# ---------------- EXTRA HELPERS (OFFICE DASHBOARD) ----------------
def get_complaints_for_mandal(district: str, mandal: str):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT id, citizen_name, mobile, location, description,
                   severity, status, escalated_to_district, created_at
            FROM complaints
            WHERE district = ? AND mandal = ?
            ORDER BY severity DESC, datetime(created_at) DESC
            """,
            (district, mandal),
        )
        rows = cur.fetchall()
    return rows

def update_complaint_status(complaint_id: int, status: str):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            "UPDATE complaints SET status = ? WHERE id = ?",
            (status, complaint_id),
        )
        con.commit()

def escalate_complaint(complaint_id: int):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            "UPDATE complaints SET escalated_to_district = 1 WHERE id = ?",
            (complaint_id,),
        )
        con.commit()

def severity_to_label(num: int) -> str:
    return {1: "Low", 2: "Medium", 3: "High"}.get(num, "Unknown")

# ----- DISTRICT DASHBOARD HELPERS -----
def get_unsolved_complaints_summary_for_district(district: str):
    """Returns list of (mandal, count_unsolved) for a district."""
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT mandal, COUNT(*)
            FROM complaints
            WHERE district = ? AND status != 'Resolved'
            GROUP BY mandal
            ORDER BY COUNT(*) DESC
            """,
            (district,),
        )
        rows = cur.fetchall()
    return rows


def get_unsolved_complaints_for_mandal(district: str, mandal: str):
    """All non-resolved complaints in a particular mandal."""
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT id, citizen_name, mobile, location, description,
                   severity, status, escalated_to_district, created_at
            FROM complaints
            WHERE district = ? AND mandal = ? AND status != 'Resolved'
            ORDER BY severity DESC, datetime(created_at) DESC
            """,
            (district, mandal),
        )
        rows = cur.fetchall()
    return rows


def get_all_complaints_for_district(district: str):
    """All complaints in a district (for stats / listing)."""
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT id, citizen_name, mobile, mandal, location, description,
                   severity, status, escalated_to_district, created_at
            FROM complaints
            WHERE district = ?
            ORDER BY datetime(created_at) DESC
            """,
            (district,),
        )
        rows = cur.fetchall()
    return rows


# Contractors
def add_contractor(name, firm_name, mobile, email, district, mandal, address):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            INSERT INTO contractors
            (contractor_name, firm_name, mobile, email, district, mandal, address)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (name, firm_name, mobile, email, district, mandal, address),
        )
        con.commit()

def search_contractor(term: str, office_district: str, office_mandal: str):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        like_term = f"%{term}%"
        if term.isdigit():
            cur.execute(
                """
                SELECT id, contractor_name, firm_name, mobile, email,
                       district, mandal, address
                FROM contractors
                WHERE (id = ? OR contractor_name LIKE ? OR firm_name LIKE ?)
                  AND district = ? AND mandal = ?
                """,
                (int(term), like_term, like_term, office_district, office_mandal),
            )
        else:
            cur.execute(
                """
                SELECT id, contractor_name, firm_name, mobile, email,
                       district, mandal, address
                FROM contractors
                WHERE (contractor_name LIKE ? OR firm_name LIKE ?)
                  AND district = ? AND mandal = ?
                """,
                (like_term, like_term, office_district, office_mandal),
            )
        rows = cur.fetchall()
    return rows

def get_all_contractors_for_mandal(district: str, mandal: str):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT id, contractor_name
            FROM contractors
            WHERE district = ? AND mandal = ?
            ORDER BY contractor_name
            """,
            (district, mandal),
        )
        rows = cur.fetchall()
    return rows

# Roads
def add_road(road_name, place_name, district, mandal,
            contractor_id, budget, build_year, last_repair_year, notes):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        cur.execute(
            """
            INSERT INTO roads
            (road_name, place_name, district, mandal,
             contractor_id, budget, build_year, last_repair_year, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                road_name,
                place_name,
                district,
                mandal,
                contractor_id,
                budget,
                build_year,
                last_repair_year,
                notes,
            ),
        )
        con.commit()

def search_road_by_place_for_mandal(place_or_city: str, district: str, mandal: str):
    with sqlite3.connect(DB_NAME) as con:
        cur = con.cursor()
        like_term = f"%{place_or_city}%"
        cur.execute(
            """
            SELECT r.id, r.road_name, r.place_name,
                   c.contractor_name, r.budget,
                   r.build_year, r.last_repair_year, r.notes
            FROM roads r
            LEFT JOIN contractors c ON r.contractor_id = c.id
            WHERE (r.place_name LIKE ? OR r.road_name LIKE ?)
              AND r.district = ? AND r.mandal = ?
            """,
            (like_term, like_term, district, mandal),
        )
        rows = cur.fetchall()
    return rows

# ---------------- UI: BACKGROUND IMAGE + GLOBAL CSS (LOGIN / PUBLIC PAGES) ----------------
def set_background(image_file: str):
    if not os.path.exists(image_file):
        return

    with open(image_file, "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(
        f"""
        <style>
        /* Hide Streamlit header */
        header[data-testid="stHeader"] {{
            display: none;
        }}

        /* Remove padding & top gaps */
        .block-container {{
            padding-top: 0 !important;
            margin-top: 0 !important;
        }}

        /* Background image */
        [data-testid="stAppViewContainer"] {{
            background: url("data:image/png;base64,{encoded}") no-repeat center center fixed;
            background-size: cover;
        }}

        /* HERO SECTION (INTERFACE + HOME) */
        .hero-container {{
            text-align: center;
            margin-top: 200px;
            animation: fadeInUp 1.3s ease-out forwards;
        }}

        .hero-title {{
            color: white;
            font-weight: 700;
            font-size: 52px;
            margin-bottom: 10px;
            text-shadow: 0 4px 14px rgba(0,0,0,0.6);
            animation: glowText 2.5s ease-in-out infinite alternate;
        }}

        .hero-subtitle {{
            font-size: 22px;
            color: #f5f5f5;
            margin-bottom: 25px;
            opacity: 0.9;
        }}

        /* Global button style + ANIMATION (public pages) */
        .stButton > button {{
            background-color: #FFD700 !important;
            color: black !important;
            padding: 12px 26px;
            font-size: 20px;
            border-radius: 999px;
            border: none;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 8px 20px rgba(0,0,0,0.35);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            animation: pulseButton 2s infinite;
        }}

        .stButton > button:hover {{
            background-color: #FFC300 !important;
            transform: translateY(-3px) scale(1.03);
            box-shadow: 0 12px 26px rgba(0,0,0,0.45);
        }}

        input {{
            border-radius: 8px !important;
            height: 40px;
        }}

        .card {{
            background: #ffffff;
            padding: 30px;
            border-radius: 15px;
            width: 380px;
            margin: 120px auto 40px auto;
            box-shadow: 0px 0px 15px rgba(0,0,0,0.25);
        }}

        .card-title {{
            text-align:center;
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 20px;
            letter-spacing: 1px;
        }}

        .field-label {{
            font-size: 14px;
            font-weight: 650;
            color: #222;
            margin-bottom: 4px;
            display: block;
        }}

        .small-link {{
            font-size: 13px;
            text-align: center;
            margin-top: 5px;
        }}

        /* KEYFRAMES */

        @keyframes fadeInUp {{
            0% {{
                opacity: 0;
                transform: translateY(40px);
            }}
            100% {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        @keyframes pulseButton {{
            0% {{
                transform: translateY(0) scale(1);
                box-shadow: 0 8px 20px rgba(0,0,0,0.35);
            }}
            50% {{
                transform: translateY(-2px) scale(1.04);
                box-shadow: 0 12px 26px rgba(0,0,0,0.5);
            }}
            100% {{
                transform: translateY(0) scale(1);
                box-shadow: 0 8px 20px rgba(0,0,0,0.35);
            }}
        }}

        @keyframes glowText {{
            0% {{
                text-shadow: 0 0 8px rgba(255, 215, 0, 0.3),
                             0 0 18px rgba(0,0,0,0.6);
            }}
            100% {{
                text-shadow: 0 0 16px rgba(255, 215, 0, 0.8),
                             0 0 26px rgba(0,0,0,0.9);
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

# ---------------- CITIZEN DASHBOARD STYLES (DARK AI UI) ----------------
def get_base64_bg(image_file: str) -> str:
    with open(image_file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

def apply_citizen_dashboard_styles():
    bg_data = None
    try:
        bg_data = get_base64_bg("bg5.jpg")
    except Exception:
        bg_data = None

    if bg_data:
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url("data:image/jpg;base64,{bg_data}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                background-repeat: no-repeat;
                font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
                color: #e5e7eb;
            }}
            .block-container {{
                background: radial-gradient(circle at top, #0f172aee 0, #020617ee 50%, #000000ee 100%);
                border-radius: 16px;
                padding-top: 1.2rem;
                padding-bottom: 1.4rem;
            }}
            h1 {{
                font-weight: 750;
                letter-spacing: 0.04em;
                color: #facc15;
            }}
            h2, h3 {{
                font-weight: 650;
                letter-spacing: 0.02em;
                color: #e5e7eb;
            }}
            .card {{
                background: rgba(15,23,42,0.95);
                border-radius: 18px;
                padding: 1.2rem 1.4rem;
                border: 1px solid rgba(148,163,184,0.35);
                box-shadow: 0 18px 45px rgba(0,0,0,0.55);
            }}
            .sub-card {{
                background: rgba(15,23,42,0.9);
                border-radius: 14px;
                padding: 0.9rem 1.0rem;
                border: 1px solid rgba(51,65,85,0.8);
            }}
            .hero-sub {{
                font-size: 0.97rem;
                color: #cbd5f5;
            }}
            .label-muted {{
                font-size: 0.8rem;
                text-transform: uppercase;
                letter-spacing: 0.08em;
                color: #9ca3af;
            }}
            .stButton > button {{
                background: linear-gradient(135deg, #facc15, #eab308);
                color: #111827;
                border-radius: 999px;
                padding: 0.35rem 1.35rem;
                border: none;
                font-weight: 650;
                font-size: 0.9rem;
                animation: pulseButton 2s infinite;
            }}
            .stButton > button:hover {{
                background: linear-gradient(135deg, #fde047, #facc15);
                color: #020617;
                box-shadow: 0 0 0 1px #facc15;
                transform: translateY(-2px) scale(1.03);
            }}
            .stFileUploader > div {{
                background-color: #020617 !important;
                border-radius: 0.75rem;
                border: 1px dashed #4b5563 !important;
                padding: 0.6rem 0.8rem;
            }}
            .stFileUploader label {{
                color: #e5e7eb !important;
                font-weight: 600 !important;
            }}
            input, textarea {{
                background-color: #020617 !important;
                color: white !important;
                border-radius: 0.55rem !important;
                border: 1px solid #4b5563 !important;
                font-size: 0.9rem !important;
            }}
            .stRadio > label, .stCheckbox > label {{
                color: white!important;
                font-size: 0.9rem;
            }}
            .stTabs [role="tablist"] {{
                gap: 0.3rem;
                border-bottom: 1px solid #1f2937;
            }}
            .stTabs [role="tab"] {{
                padding-top: 0.4rem;
                padding-bottom: 0.6rem;
                font-weight: 600;
                font-size: 0.9rem;
            }}
            ul {{
                margin-bottom: 0.2rem;
            }}

            @keyframes pulseButton {{
                0% {{
                    transform: translateY(0) scale(1);
                    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
                }}
                50% {{
                    transform: translateY(-2px) scale(1.04);
                    box-shadow: 0 12px 26px rgba(0,0,0,0.5);
                }}
                100% {{
                    transform: translateY(0) scale(1);
                    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
                }}
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            .stApp {
                background: radial-gradient(circle at top, #0f172a 0, #020617 50%, #000000 100%);
                font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
                color: #e5e7eb;
            }
            h1 {
                font-weight: 750;
                letter-spacing: 0.04em;
                color: #facc15;
            }
            h2, h3 {
                font-weight: 650;
                letter-spacing: 0.02em;
                color: #e5e7eb;
            }
            .card {
                background: rgba(15,23,42,0.95);
                border-radius: 18px;
                padding: 1.2rem 1.4rem;
                border: 1px solid rgba(148,163,184,0.35);
                box-shadow: 0 18px 45px rgba(0,0,0,0.55);
            }
            .sub-card {
                background: rgba(15,23,42,0.9);
                border-radius: 14px;
                padding: 0.9rem 1.0rem;
                border: 1px solid rgba(51,65,85,0.8);
            }
            .hero-sub {
                font-size: 0.97rem;
                color: #cbd5f5;
            }
            .label-muted {
                font-size: 0.8rem;
                text-transform: uppercase;
                letter-spacing: 0.08em;
                color: #9ca3af;
            }
            .stButton > button {
                background: linear-gradient(135deg, #facc15, #eab308);
                color: #111827;
                border-radius: 999px;
                padding: 0.35rem 1.35rem;
                border: none;
                font-weight: 650;
                font-size: 0.9rem;
                animation: pulseButton 2s infinite;
            }
            .stButton > button:hover {
                background: linear-gradient(135deg, #fde047, #facc15);
                color: #020617;
                box-shadow: 0 0 0 1px #facc15;
                transform: translateY(-2px) scale(1.03);
            }
            .stFileUploader > div {
                background-color: #020617 !important;
                border-radius: 0.75rem;
                border: 1px dashed #4b5563 !important;
                padding: 0.6rem 0.8rem;
            }
            .stFileUploader label {
                color: #e5e7eb !important;
                font-weight: 600 !important;
            }
            input, textarea {
                background-color: #020617 !important;
                color: white !important;
                border-radius: 0.55rem !important;
                border: 1px solid #4b5563 !important;
                font-size: 0.9rem !important;
            }
            .stRadio > label, .stCheckbox > label {
                color: white!important;
                font-size: 0.9rem;
            }
            .stTabs [role="tablist"] {
                gap: 0.3rem;
                border-bottom: 1px solid #1f2937;
            }
            .stTabs [role="tab"] {
                padding-top: 0.4rem;
                padding-bottom: 0.6rem;
                font-weight: 600;
                font-size: 0.9rem;
            }
            ul {
                margin-bottom: 0.2rem;
            }

            @keyframes pulseButton {
                0% {
                    transform: translateY(0) scale(1);
                    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
                }
                50% {
                    transform: translateY(-2px) scale(1.04);
                    box-shadow: 0 12px 26px rgba(0,0,0,0.5);
                }
                100% {
                    transform: translateY(0) scale(1);
                    box-shadow: 0 8px 20px rgba(0,0,0,0.35);
                }
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

# ---------------- AI UTILITIES FOR CITIZEN PORTAL ----------------
def simulate_ai_analysis(media):
    with st.spinner("Analyzing media..."):
        time.sleep(2)
    problem_types = ["Pothole", "Crack", "Waterlogging", "Bad road surface", "No Issue Detected"]
    severities = ["Low", "Medium", "High", "Critical"]
    problem_type = random.choice(problem_types)
    severity = random.choice(severities)
    confidence = random.randint(85, 99)
    return problem_type, severity, confidence

def get_solutions(problem_type, severity):
    solutions = {
        ("Pothole", "Low"): ["Monitor the the area periodically.", "Apply minor patch if needed.", "Schedule routine maintenance."],
        ("Pothole", "Medium"): ["Fill with asphalt or concrete.", "Install temporary barricades.", "Inspect surrounding area."],
        ("Pothole", "High"): ["Immediate filling required.", "Barricading needed.", "Inspection needed.", "Traffic diversion if necessary."],
        ("Pothole", "Critical"): ["Emergency repair within 24 hours.", "Full road closure.", "Professional assessment.", "Reinforce underlying structure."],

        ("Crack", "Low"): ["Seal the crack with filler.", "Monitor for expansion.", "Apply surface treatment."],
        ("Crack", "Medium"): ["Widen and fill the crack.", "Check for underlying damage.", "Schedule resurfacing."],
        ("Crack", "High"): ["Immediate repair with patching.", "Inspect for structural issues.", "Temporary traffic control."],
        ("Crack", "Critical"): ["Full reconstruction of the section.", "Engineering evaluation.", "Immediate closure and detour."],

        ("Waterlogging", "Low"): ["Improve drainage with minor adjustments.", "Clear debris from drains.", "Monitor weather conditions."],
        ("Waterlogging", "Medium"): ["Install additional drains.", "Grade the surface for better runoff.", "Inspect sewer systems."],
        ("Waterlogging", "High"): ["Pump out water immediately.", "Repair or replace faulty drains.", "Barricade affected areas."],
        ("Waterlogging", "Critical"): ["Emergency pumping and drainage.", "Evacuate if necessary.", "Full infrastructure overhaul."],

        ("Bad road surface", "Low"): ["Apply surface seal.", "Fill minor depressions.", "Routine sweeping and cleaning."],
        ("Bad road surface", "Medium"): ["Partial resurfacing.", "Repair potholes and cracks.", "Improve base layer."],
        ("Bad road surface", "High"): ["Full resurfacing required.", "Structural inspection.", "Traffic management during repair."],
        ("Bad road surface", "Critical"): ["Complete reconstruction.", "Geotechnical assessment.", "Long-term closure for major work."],
    }
    return solutions.get((problem_type, severity), ["No specific solutions available."])

def determine_department(road_name, address_locality):
    text = f"{road_name} {address_locality}".lower()
    if "nh" in text or "national highway" in text:
        return "NHAI (National Highways Authority of India)"
    if "ring road" in text or "orr" in text:
        return "GHMC / HMDA (Urban Development Authority)"
    if "hyderabad" in text or "ghmc" in text or "hmda" in text:
        return "GHMC / HMDA (Urban Development Authority)"
    if "state highway" in text or "sh-" in text or "pwd" in text:
        return "PWD (Public Works Department)"
    if "village" in text or "gram panchayat" in text or "gp" in text or "rural" in text or "mandal" in text:
        return "Panchayat / Rural Roads"
    return "Municipal Corporation"

def estimate_repair_window(severity):
    mapping = {
        "Low": "10–15 days",
        "Medium": "5–7 days",
        "High": "48–72 hours",
        "Critical": "Immediate attention required",
    }
    return mapping.get(severity, "Not specified")

def predict_completion_date(severity):
    now = datetime.now()
    if severity == "Low":
        days = 15
    elif severity == "Medium":
        days = 7
    elif severity == "High":
        days = 3
    elif severity == "Critical":
        return "As soon as possible (within 24 hours expected)"
    else:
        return "Not available"
    date = now + timedelta(days=days)
    return date.strftime("%d-%m-%Y")

def generate_complaint_id():
    # ensure complaints list exists
    if "complaints" not in st.session_state:
        st.session_state.complaints = []
    count = len(st.session_state.complaints) + 1
    return f"SRVY-CMP-{datetime.now().year}-{count:04d}"

def generate_complaint_letter(full_name, address_locality, road_name, problem_type, severity):
    today = datetime.now().strftime("%d-%m-%Y")
    return f"""
To,
The Executive Engineer / Road Maintenance Officer
[Relevant Department]

Subject: Complaint regarding {problem_type} on {road_name}

Sir/Madam,

I, {full_name}, resident of {address_locality}, would like to bring to your notice a serious road issue at:
Road: {road_name}
Location: {address_locality}

Issue details:
- Problem type: {problem_type}
- Severity: {severity}

This issue is causing inconvenience and poses a risk to road users. I request you to kindly inspect the location and take necessary repair action at the earliest.

I am also enclosing photographic/video evidence of the issue.

Thanking you,

Yours faithfully,
{full_name}
[Contact Number]
Date: {today}
"""

def normalize_mobile(mobile_str: str) -> str:
    digits = re.sub(r"\D", "", mobile_str)
    if len(digits) < 10:
        return ""
    return digits[-10:]

# ---------------- PAGE NAVIGATION FLAGS ----------------
if "page" not in st.session_state:
    st.session_state.page = "interface"

# Initialize session_state defaults (single place)
st.session_state.setdefault("show_forgot_office", False)
st.session_state.setdefault("show_forgot_citizen", False)
st.session_state.setdefault("show_forgot_district", False)

st.session_state.setdefault("office_logged_in", False)
st.session_state.setdefault("citizen_logged_in", False)
st.session_state.setdefault("district_logged_in", False)

st.session_state.setdefault("office_name", "")
st.session_state.setdefault("office_district", "Select District")
st.session_state.setdefault("office_mandal", "")
st.session_state.setdefault("office_email", "")

st.session_state.setdefault("citizen_name", "")
st.session_state.setdefault("citizen_district", "Select District")
st.session_state.setdefault("citizen_mandal", "")
st.session_state.setdefault("citizen_email", "")
st.session_state.setdefault("citizen_mobile", "")

st.session_state.setdefault("district_name", "")
st.session_state.setdefault("district_district", "Select District")
st.session_state.setdefault("district_email", "")

# complaints list for session usage
st.session_state.setdefault("complaints", [])

def go_to(page_name: str):
    st.session_state.page = page_name
    st.rerun()

# ---------------- PAGES ----------------
# --- INTERFACE PAGE ---
def interface_page():
    st.markdown(
        """
        <div class="hero-container">
            <h1 class="hero-title">Welcome</h1>
            <p class="hero-subtitle">Start your application</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        start = st.button("GET STARTED", use_container_width=True)
    if start:
        go_to("home")

def home_page():
    st.markdown(
        """
        <div class="hero-container">
            <h1 class="hero-title">Smart Road Interface</h1>
            <p class="hero-subtitle">Choose your portal to continue</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='margin-top:25px;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        office = st.button("OFFICE", use_container_width=True)
    with col2:
        citizen = st.button("CITIZEN", use_container_width=True)
    with col3:
        district = st.button("DISTRICT", use_container_width=True)
    if office:
        go_to("office_login")
    if citizen:
        go_to("citizen_login")
    if district:
        go_to("district_login")

# -------- OFFICE LOGIN & SIGNUP --------
def office_login_page():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-title'>OFFICE LOGIN</div>", unsafe_allow_html=True)
    st.markdown("<span class='field-label'>Username</span>", unsafe_allow_html=True)
    login_email = st.text_input("Username", key="office_login_email", label_visibility="collapsed", placeholder="Registered email")
    st.markdown("<span class='field-label'>Password</span>", unsafe_allow_html=True)
    login_password = st.text_input("Password", type="password", key="office_login_password", label_visibility="collapsed", placeholder="Enter password")
    login_btn = st.button("LOGIN", use_container_width=True)
    col_fp, col_new = st.columns(2)
    with col_fp:
        fp_clicked = st.button("Forgot password", key="office_btn_fp", use_container_width=True)
    with col_new:
        create_new = st.button("New account", key="office_btn_new", use_container_width=True)

    if login_btn:
        if login_email.strip() == "" or login_password.strip() == "":
            st.warning("Please enter both Username and Password.")
        else:
            if validate_office_login(login_email, login_password):
                user = get_office_user(login_email)
                if user:
                    name, district, mandal, email = user
                    st.session_state.office_logged_in = True
                    st.session_state.office_name = name
                    st.session_state.office_district = district or "Select District"
                    st.session_state.office_mandal = mandal or ""
                    st.session_state.office_email = email
                    st.success(f"Login successful! Welcome, {name}.")
                    go_to("office_dashboard")
                else:
                    st.error("User not found, though login validated.")
            else:
                st.error("Invalid username or password.")

    if fp_clicked:
        st.session_state.show_forgot_office = True
    if create_new:
        st.session_state.show_forgot_office = False
        go_to("office_signup")

    if st.session_state.show_forgot_office:
        st.markdown("<hr style='margin:15px 0;'>", unsafe_allow_html=True)
        st.markdown("<p style='font-size:14px; font-weight:600;'>Reset Password</p>", unsafe_allow_html=True)
        fp_email = st.text_input("Enter your registered email", key="office_fp_email")
        reset_btn = st.button("Send reset link", key="office_reset_btn", use_container_width=True)
        if reset_btn:
            if fp_email.strip() == "":
                st.warning("Please enter your registered email.")
            else:
                if office_email_exists(fp_email):
                    token = generate_reset_token()
                    send_reset_email_demo(fp_email, token)
                else:
                    st.error("No office account found with this email.")
    st.markdown("</div>", unsafe_allow_html=True)

def office_signup_page():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-title'>New Office Account</div>", unsafe_allow_html=True)
    name = st.text_input("Full Name", key="office_name")
    email = st.text_input("Email ID", key="office_email")
    district_list = ["Select District"] + sorted(TELANGANA_DATA.keys())
    district = st.selectbox("Select District", district_list, key="office_district")
    # safe guard: only read TELANGANA_DATA when district is valid
    if district in TELANGANA_DATA:
        mandal_list = ["Select Mandal"] + TELANGANA_DATA[district]
    else:
        mandal_list = ["Select Mandal"]
    mandal = st.selectbox("Select Mandal", mandal_list, key="office_mandal")
    password = st.text_input("Password", type="password", key="office_password")
    confirm_password = st.text_input("Confirm Password", type="password", key="office_cpassword")
    col_create, col_back = st.columns(2)
    with col_create:
        create_btn = st.button("CREATE ACCOUNT", key="office_create_btn", use_container_width=True)
    with col_back:
        back_login = st.button("Back to Login", key="office_back_btn", use_container_width=True)
    if create_btn:
        if (name.strip() == "" or email.strip() == "" or district == "Select District" or mandal == "Select Mandal" or password.strip() == "" or confirm_password.strip() == ""):
            st.warning("Please fill all fields.")
        elif password != confirm_password:
            st.error("Passwords do not match.")
        else:
            success, msg = create_office_user(name, email, district, mandal, password)
            if success:
                st.success(msg + " You can now login.")
            else:
                st.error(msg)
    if back_login:
        st.session_state.show_forgot_office = False
        go_to("office_login")
    st.markdown("</div>", unsafe_allow_html=True)

# -------- CITIZEN LOGIN & SIGNUP --------
def citizen_login_page():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-title'>CITIZEN LOGIN</div>", unsafe_allow_html=True)
    st.markdown("<span class='field-label'>Username</span>", unsafe_allow_html=True)
    login_email = st.text_input("Username", key="citizen_login_email", label_visibility="collapsed", placeholder="Registered email")
    st.markdown("<span class='field-label'>Password</span>", unsafe_allow_html=True)
    login_password = st.text_input("Password", type="password", key="citizen_login_password", label_visibility="collapsed", placeholder="Enter password")
    login_btn = st.button("LOGIN", use_container_width=True, key="citizen_login_btn")
    col_fp, col_new = st.columns(2)
    with col_fp:
        fp_clicked = st.button("Forgot password", key="citizen_btn_fp", use_container_width=True)
    with col_new:
        create_new = st.button("New account", key="citizen_btn_new", use_container_width=True)
    if login_btn:
        if login_email.strip() == "" or login_password.strip() == "":
            st.warning("Please enter both Username and Password.")
        else:
            if validate_citizen_login(login_email, login_password):
                user = get_citizen_user(login_email)
                if user:
                    name, district, mandal, email, mobile = user
                    st.session_state.citizen_logged_in = True
                    st.session_state.citizen_name = name
                    st.session_state.citizen_district = district or "Select District"
                    st.session_state.citizen_mandal = mandal or ""
                    st.session_state.citizen_email = email
                    st.session_state.citizen_mobile = mobile
                    st.success(f"Login successful! Welcome, {name}.")
                    go_to("citizen_dashboard")
                else:
                    st.error("User not found, though login validated.")
            else:
                st.error("Invalid username or password.")
    if fp_clicked:
        st.session_state.show_forgot_citizen = True
    if create_new:
        st.session_state.show_forgot_citizen = False
        go_to("citizen_signup")
    if st.session_state.show_forgot_citizen:
        st.markdown("<hr style='margin:15px 0;'>", unsafe_allow_html=True)
        st.markdown("<p style='font-size:14px; font-weight:600;'>Reset Password</p>", unsafe_allow_html=True)
        fp_email = st.text_input("Enter your registered email", key="citizen_fp_email")
        reset_btn = st.button("Send reset link", key="citizen_reset_btn", use_container_width=True)
        if reset_btn:
            if fp_email.strip() == "":
                st.warning("Please enter your registered email.")
            else:
                if citizen_email_exists(fp_email):
                    token = generate_reset_token()
                    send_reset_email_demo(fp_email, token)
                else:
                    st.error("No citizen account found with this email.")
    st.markdown("</div>", unsafe_allow_html=True)

def citizen_signup_page():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-title'>New Citizen Account</div>", unsafe_allow_html=True)
    name = st.text_input("Full Name", key="citizen_name")
    father_name = st.text_input("Father Name", key="citizen_father")
    email = st.text_input("Email ID", key="citizen_email")
    mobile = st.text_input("Mobile Number", key="citizen_mobile")
    district_list = ["Select District"] + sorted(TELANGANA_DATA.keys())
    district = st.selectbox("Select District", district_list, key="citizen_district")
    # safe guard: only read TELANGANA_DATA when district is valid
    if district in TELANGANA_DATA:
        mandal_list = ["Select Mandal"] + TELANGANA_DATA[district]
    else:
        mandal_list = ["Select Mandal"]
    mandal = st.selectbox("Select Mandal", mandal_list, key="citizen_mandal")
    password = st.text_input("Create Password", type="password", key="citizen_pass")
    confirm_password = st.text_input("Re-enter Password", type="password", key="citizen_cpass")
    col_create, col_back = st.columns(2)
    with col_create:
        create_btn = st.button("CREATE ACCOUNT", key="citizen_create_btn", use_container_width=True)
    with col_back:
        back_login = st.button("Back to Login", key="citizen_back_btn", use_container_width=True)
    if create_btn:
        if (name.strip() == "" or father_name.strip() == "" or email.strip() == "" or mobile.strip() == "" or district == "Select District" or mandal == "Select Mandal" or password.strip() == "" or confirm_password.strip() == ""):
            st.warning("Please fill all fields.")
        elif not mobile.isdigit() or len(mobile) != 10:
            st.error("Please enter a valid 10-digit mobile number.")
        elif password != confirm_password:
            st.error("Passwords do not match.")
        else:
            success, msg = create_citizen_user(name, father_name, email, mobile, district, mandal, password)
            if success:
                st.success(msg + " You can now login.")
            else:
                st.error(msg)
    if back_login:
        st.session_state.show_forgot_citizen = False
        go_to("citizen_login")
    st.markdown("</div>", unsafe_allow_html=True)

# -------- DISTRICT LOGIN & SIGNUP --------
def district_login_page():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-title'>DISTRICT LOGIN</div>", unsafe_allow_html=True)
    st.markdown("<span class='field-label'>Username</span>", unsafe_allow_html=True)
    login_email = st.text_input("Username", key="district_login_email", label_visibility="collapsed", placeholder="Registered email")
    st.markdown("<span class='field-label'>Password</span>", unsafe_allow_html=True)
    login_password = st.text_input("Password", type="password", key="district_login_password", label_visibility="collapsed", placeholder="Enter password")
    login_btn = st.button("LOGIN", use_container_width=True, key="district_login_btn")
    col_fp, col_new = st.columns(2)
    with col_fp:
        fp_clicked = st.button("Forgot password", key="district_btn_fp", use_container_width=True)
    with col_new:
        create_new = st.button("New account", key="district_btn_new", use_container_width=True)
    if login_btn:
        if login_email.strip() == "" or login_password.strip() == "":
            st.warning("Please enter both Username and Password.")
        else:
            if validate_district_login(login_email, login_password):
                user = get_district_user(login_email)
                if user:
                    name, district, email_db = user
                    st.session_state.district_logged_in = True
                    st.session_state.district_name = name
                    st.session_state.district_district = district or "Select District"
                    st.session_state.district_email = email_db
                    st.success(f"Login successful! Welcome, {name}.")
                    go_to("district_dashboard")
                else:
                    st.error("User not found, though login validated.")
            else:
                st.error("Invalid username or password.")
    if fp_clicked:
        st.session_state.show_forgot_district = True
    if create_new:
        st.session_state.show_forgot_district = False
        go_to("district_signup")
    if st.session_state.show_forgot_district:
        st.markdown("<hr style='margin:15px 0;'>", unsafe_allow_html=True)
        st.markdown("<p style='font-size:14px; font-weight:600;'>Reset Password</p>", unsafe_allow_html=True)
        fp_email = st.text_input("Enter your registered email", key="district_fp_email")
        reset_btn = st.button("Send reset link", key="district_reset_btn", use_container_width=True)
        if reset_btn:
            if fp_email.strip() == "":
                st.warning("Please enter your registered email.")
            else:
                if district_email_exists(fp_email):
                    token = generate_reset_token()
                    send_reset_email_demo(fp_email, token)
                else:
                    st.error("No district account found with this email.")
    st.markdown("</div>", unsafe_allow_html=True)

def district_signup_page():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown("<div class='card-title'>New District Account</div>", unsafe_allow_html=True)

    name = st.text_input("Full Name", key="district_name")
    email = st.text_input("Email ID", key="district_email")

    district_list = ["Select District"] + sorted(TELANGANA_DATA.keys())
    # use a consistent key for district selection in district signup
    district = st.selectbox("Select District", district_list, key="district_sel")

    # safe guard: only read TELANGANA_DATA when district is valid
    if district in TELANGANA_DATA:
        mandal_list = ["Select Mandal"] + TELANGANA_DATA[district]
    else:
        mandal_list = ["Select Mandal"]

    mandal = st.selectbox("Select Mandal", mandal_list, key="district_mandal")

    password = st.text_input("Create Password", type="password", key="district_pass")
    confirm_password = st.text_input("Re-enter Password", type="password", key="district_cpass")

    col_create, col_back = st.columns(2)
    with col_create:
        create_btn = st.button("CREATE ACCOUNT", key="district_create_btn", use_container_width=True)
    with col_back:
        back_login = st.button("Back to Login", key="district_back_btn", use_container_width=True)

    if create_btn:
        if (name.strip() == "" or email.strip() == "" or district == "Select District" or mandal == "Select Mandal" or password.strip() == "" or confirm_password.strip() == ""):
            st.warning("Please fill all fields.")
        elif password != confirm_password:
            st.error("Passwords do not match.")
        else:
            success, msg = create_district_user(name, email, district, password)
            if success:
                st.success(msg + " You can now login.")
            else:
                st.error(msg)

    if back_login:
        st.session_state.show_forgot_district = False
        go_to("district_login")

    st.markdown("</div>", unsafe_allow_html=True)

def district_dashboard_page():
    if not st.session_state.get("district_logged_in", False):
        st.warning("Please login as District user to access this page.")
        if st.button("Go to District Login"):
            go_to("district_login")
        return

    name = st.session_state.get("district_name", "District User")
    district = st.session_state.get("district_district", "Unknown District")

    st.markdown(f"### District Dashboard – {district}")
    st.markdown(f"Welcome, **{name}**")

    tab1, tab2 = st.tabs(["1️⃣ Unsolved complaints in Mandals", "2️⃣ All complaints & stats"])

    # ----- TAB 1: Unsolved Complaints in Mandals -----
    with tab1:
        st.subheader("Unresolved complaints grouped by Mandal")
        summary = get_unsolved_complaints_summary_for_district(district)
        if not summary:
            st.info("No unresolved complaints in this district. 🎉")
        else:
            st.write("**Unresolved complaints per mandal:**")
            st.table({"Mandal": [m for m, c in summary], "Unresolved Complaints": [c for m, c in summary]})
            mandal_names = [m for m, c in summary]
            selected_mandal = st.selectbox("Select a mandal to view details", mandal_names, key="district_mandal_select")
            if selected_mandal:
                complaints = get_unsolved_complaints_for_mandal(district, selected_mandal)
                st.markdown(f"#### Unresolved complaints in **{selected_mandal}**")
                if not complaints:
                    st.info("No unresolved complaints in this mandal.")
                else:
                    for (cid, cname, cmobile, loc, desc, sev, status, esc, created) in complaints:
                        with st.expander(f"#{cid} | {severity_to_label(sev)} | {loc} | Status: {status}"):
                            st.write(f"**Citizen:** {cname} ({cmobile})")
                            st.write(f"**Location:** {loc}")
                            st.write(f"**Description:** {desc}")
                            st.write(f"**Severity:** {severity_to_label(sev)}")
                            st.write(f"**Filed on:** {created}")
                            st.write(f"**Escalated to District:** {'Yes' if esc else 'No'}")
                            st.markdown("---")
                            st.markdown("**Update status (District level)**")
                            col_s1, col_s2, col_s3 = st.columns(3)
                            with col_s1:
                                new_status = st.selectbox("New status", ["Pending", "In-Progress", "Resolved"],
                                    index=["Pending", "In-Progress", "Resolved"].index(status) if status in ["Pending", "In-Progress", "Resolved"] else 0,
                                    key=f"dist_status_{cid}")
                            with col_s2:
                                if st.button("Save status", key=f"dist_save_{cid}", use_container_width=True):
                                    update_complaint_status(cid, new_status)
                                    st.success(f"Status updated to **{new_status}**.")
                                    st.rerun()
                            with col_s3:
                                if not esc:
                                    if st.button("Mark as escalated", key=f"dist_esc_{cid}", use_container_width=True):
                                        escalate_complaint(cid)
                                        st.success("Complaint marked as escalated.")
                                        st.rerun()
                                else:
                                    st.caption("Already escalated.")

    # ----- TAB 2: All complaints & statistics -----
    with tab2:
        st.subheader("All complaints received in this district")
        rows = get_all_complaints_for_district(district)
        if not rows:
            st.info("No complaints recorded yet for this district.")
        else:
            total = len(rows)
            pending = sum(1 for r in rows if r[7] == "Pending")
            in_progress = sum(1 for r in rows if r[7] == "In-Progress")
            resolved = sum(1 for r in rows if r[7] == "Resolved")
            mandal_set = {r[3] for r in rows}
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.metric("Total complaints", total)
            with c2:
                st.metric("Pending", pending)
            with c3:
                st.metric("In-Progress", in_progress)
            with c4:
                st.metric("Resolved", resolved)
            st.caption(f"Active mandals with complaints: {len(mandal_set)}")
            st.markdown("#### All complaints")
            table_data = {
                "ID": [r[0] for r in rows],
                "Citizen": [r[1] for r in rows],
                "Mobile": [r[2] for r in rows],
                "Mandal": [r[3] for r in rows],
                "Location": [r[4] for r in rows],
                "Severity": [severity_to_label(r[6]) for r in rows],
                "Status": [r[7] for r in rows],
                "Filed on": [r[9] for r in rows],
            }
            st.dataframe(table_data, use_container_width=True)

# -------- CITIZEN DASHBOARD (AI PORTAL) --------
def citizen_dashboard_page():
    if not st.session_state.get("citizen_logged_in", False):
        st.warning("Please login as Citizen to access this page.")
        if st.button("Go to Citizen Login"):
            go_to("citizen_login")
        return

    apply_citizen_dashboard_styles()

    # ensure session keys for analysis exist
    st.session_state.setdefault("analysis_done", False)
    st.session_state.setdefault("problem_type", None)
    st.session_state.setdefault("severity", None)
    st.session_state.setdefault("confidence", None)
    st.session_state.setdefault("uploaded_file", None)
    st.session_state.setdefault("media_type", None)
    st.session_state.setdefault("complaints", st.session_state.get("complaints", []))
    st.session_state.setdefault("complaint_letter_draft", "")
    st.session_state.setdefault("letter_ready", False)

    col1, col2 = st.columns([2.2, 1.1])
    with col1:
        st.title("Smart Road Vision Yojana")
        st.markdown(
            """
            <p class="hero-sub">
            AI-assisted road problem detection and citizen-friendly complaint management – 
            detect potholes, cracks, waterlogging, then raise a smart complaint with predicted repair window.
            </p>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<span class="label-muted">CURRENT SESSION</span>', unsafe_allow_html=True)
        total = len(st.session_state.complaints)
        st.metric("Complaints Logged", total)
        if st.session_state.severity:
            st.caption(f"Last detected severity: **{st.session_state.severity}**")
        else:
            st.caption("No analysis done yet.")
        st.markdown('</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["1️⃣ Media Analysis", "2️⃣ Raise your complaint", "3️⃣ Track complaint"])

    # TAB 1 - Media Analysis
    with tab1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("AI Media Analysis")
        st.markdown("<p class='hero-sub'>Upload a road image or video. The AI simulator will detect the type of issue, assess severity, and estimate confidence.</p>", unsafe_allow_html=True)
        col_left, col_right = st.columns([1.2, 1.2])
        with col_left:
            media_type = st.radio("Select media type:", ("Image", "Video"), key="media_type_radio")
            uploaded_file = None
            if media_type == "Image":
                uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"], key="image_uploader")
            else:
                uploaded_file = st.file_uploader("Choose a video...", type=["mp4", "avi", "mov", "mkv"], key="video_uploader")
            if uploaded_file is not None:
                if st.button("Analyze Media", key="analyze_button"):
                    problem_type, severity, confidence = simulate_ai_analysis(uploaded_file)
                    st.session_state.analysis_done = True
                    st.session_state.problem_type = problem_type
                    st.session_state.severity = severity
                    st.session_state.confidence = confidence
                    st.session_state.uploaded_file = uploaded_file
                    st.session_state.media_type = media_type
                    st.success("Analysis Complete! You can now raise a complaint.")
                    st.rerun()
            else:
                st.info("Upload an image or video to enable AI analysis.")
        with col_right:
            st.markdown('<div class="sub-card">', unsafe_allow_html=True)
            st.markdown('<span class="label-muted">PREVIEW</span>', unsafe_allow_html=True)
            if st.session_state.uploaded_file is not None:
                if st.session_state.media_type == "Image":
                    try:
                        image = Image.open(st.session_state.uploaded_file)
                        st.image(image, caption="Uploaded Image", use_container_width=True)
                    except Exception:
                        st.write("Cannot preview image.")
                else:
                    st.video(st.session_state.uploaded_file)
            else:
                st.caption("No media uploaded yet.")
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("---")
        if st.session_state.analysis_done:
            st.subheader("Analysis Results")
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.markdown("**Problem Type**")
                st.write(st.session_state.problem_type)
            with col_b:
                st.markdown("**Severity**")
                st.write(st.session_state.severity)
            with col_c:
                st.markdown("**Confidence**")
                st.write(f"{st.session_state.confidence}%")
            if st.session_state.problem_type != "No Issue Detected":
                st.markdown("**Recommended Solutions**")
                st.markdown('<div class="sub-card">', unsafe_allow_html=True)
                for s in get_solutions(st.session_state.problem_type, st.session_state.severity):
                    st.markdown(f"- {s}")
                st.markdown('</div>', unsafe_allow_html=True)
                st.warning("Potential issue detected. On-ground inspection is recommended.")
            else:
                st.info("No major issues detected in the media.")
        else:
            st.caption("Run an analysis to see results and recommended solutions here.")
        st.markdown('</div>', unsafe_allow_html=True)

    # TAB 2 - Raise complaint
    with tab2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Raise your complaint")
        st.markdown("<p class='hero-sub'>Review the AI detection, enter your details, District & Mandal, generate a formal complaint letter, then submit.</p>", unsafe_allow_html=True)
        st.markdown('<div class="sub-card">', unsafe_allow_html=True)
        st.markdown('<span class="label-muted">DETECTED ISSUE (FROM AI)</span>', unsafe_allow_html=True)
        col_ai1, col_ai2, col_ai3, col_ai4 = st.columns(4)
        with col_ai1:
            st.text_input("Problem Type", value=st.session_state.problem_type or "", disabled=True)
        with col_ai2:
            st.text_input("Severity", value=st.session_state.severity or "", disabled=True)
        with col_ai3:
            st.text_input("Confidence", value=f"{st.session_state.confidence}%" if st.session_state.confidence else "", disabled=True)
        with col_ai4:
            st.text_input("Media", value=f"{st.session_state.media_type} uploaded" if st.session_state.uploaded_file else "", disabled=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("")
        st.markdown('<span class="label-muted">COMPLAINANT & LOCATION DETAILS</span>', unsafe_allow_html=True)
        col_user1, col_user2 = st.columns(2)
        with col_user1:
            full_name = st.text_input("Full Name *", value=st.session_state.get("citizen_name", ""), placeholder="Enter your full name")
            mobile_number_raw = st.text_input("Mobile Number *", value=st.session_state.get("citizen_mobile", ""), placeholder="Enter mobile number (with or without +91)")
            email = st.text_input("Email (optional)", value=st.session_state.get("citizen_email", ""), placeholder="Enter your email address")
        with col_user2:
            address_locality = st.text_input("Address / Locality *", placeholder="Enter your address or locality")
            road_name_cmp = st.text_input("Road Name *", placeholder="Enter the road name where the issue is")
            landmark = st.text_input("Landmark (optional)", placeholder="Enter a nearby landmark")
        st.markdown("")
        st.markdown('<span class="label-muted">DISTRICT & MANDAL</span>', unsafe_allow_html=True)
        col_dm1, col_dm2 = st.columns(2)
        with col_dm1:
            district_list = ["Select District"] + sorted(TELANGANA_DATA.keys())
            complaint_district = st.selectbox("District *", district_list, key="cmp_district")
        with col_dm2:
            if complaint_district in TELANGANA_DATA:
                mandal_list = ["Select Mandal"] + TELANGANA_DATA[complaint_district]
            else:
                mandal_list = ["Select Mandal"]
            complaint_mandal = st.selectbox("Mandal *", mandal_list, key="cmp_mandal")
        st.markdown("")
        st.markdown('<span class="label-muted">LOCATION OPTION</span>', unsafe_allow_html=True)
        location_method = st.radio("Choose location option:", ("Use Google Maps (search address)", "Enter address only"), key="location_method_raise")
        maps_address = ""
        maps_link = ""
        if location_method == "Use Google Maps (search address)":
            maps_address = st.text_input("Location / Address for Google Maps", placeholder="e.g., MG Road, Hyderabad or 'Near Bus Stop, ABC Nagar'", key="maps_address_raise")
            if maps_address.strip():
                encoded = urllib.parse.quote_plus(maps_address.strip())
                maps_link = f"https://www.google.com/maps/search/?api=1&query={encoded}"
                st.markdown(f"[Open this location in Google Maps]({maps_link})")
        else:
            st.info("Location will be inferred from Address, Road Name and Landmark.")
        st.markdown("---")
        st.subheader("Step 2: Generate and review complaint letter")
        if st.button("Generate Complaint Letter"):
            errors = []
            if not full_name.strip():
                errors.append("Full Name is required to generate letter.")
            if not address_locality.strip():
                errors.append("Address / Locality is required to generate letter.")
            if not road_name_cmp.strip():
                errors.append("Road Name is required to generate letter.")
            if complaint_district == "Select District":
                errors.append("Please select District.")
            if complaint_mandal == "Select Mandal":
                errors.append("Please select Mandal.")
            if errors:
                for e in errors:
                    st.error(e)
                st.session_state.letter_ready = False
            else:
                problem_for_letter = st.session_state.problem_type or "Road issue"
                severity_for_letter = st.session_state.severity or "Not specified"
                draft = generate_complaint_letter(full_name, address_locality, road_name_cmp, problem_for_letter, severity_for_letter)
                st.session_state.complaint_letter_draft = draft
                st.session_state.letter_ready = True
                st.success("Complaint letter generated. Please review and edit if needed.")
        final_letter_text = ""
        if st.session_state.letter_ready:
            st.markdown('<div class="sub-card">', unsafe_allow_html=True)
            final_letter_text = st.text_area("Editable Complaint Letter (this will be sent to officials)", value=st.session_state.complaint_letter_draft, height=300, key="complaint_letter_editor")
            reviewed = st.checkbox("I have reviewed and confirm the above complaint letter.")
            st.markdown('</div>', unsafe_allow_html=True)
            if st.button("Submit Complaint"):
                if not reviewed:
                    st.error("Please confirm that you have reviewed the complaint letter.")
                else:
                    errors = []
                    cleaned_mobile = normalize_mobile(mobile_number_raw)
                    if not full_name.strip():
                        errors.append("Full Name is required.")
                    if not cleaned_mobile:
                        errors.append("Mobile Number must contain at least 10 digits.")
                    if email and not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                        errors.append("Email must be valid if provided.")
                    if not address_locality.strip():
                        errors.append("Address / Locality is required.")
                    if not road_name_cmp.strip():
                        errors.append("Road Name is required.")
                    if complaint_district == "Select District":
                        errors.append("District is required.")
                    if complaint_mandal == "Select Mandal":
                        errors.append("Mandal is required.")
                    if location_method == "Use Google Maps (search address)" and not maps_address.strip():
                        errors.append("Please enter a location/address for Google Maps search, or switch to 'Enter address only'.")
                    if errors:
                        for e in errors:
                            st.error(e)
                    else:
                        responsible_dept = determine_department(road_name_cmp, address_locality)
                        window = estimate_repair_window(st.session_state.severity or "")
                        predicted_date = predict_completion_date(st.session_state.severity or "")
                        complaint_id = generate_complaint_id()
                        submission_date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
                        last_updated = submission_date
                        status = "Submitted"
                        duplicate = None
                        for c in st.session_state.complaints:
                            if (c["Road Name"].lower() == road_name_cmp.lower() and c["Address / Locality"].lower() == address_locality.lower() and c["Problem Type"] == (st.session_state.problem_type or c["Problem Type"])):
                                duplicate = c
                                break
                        if duplicate:
                            st.warning(f"Similar complaint exists: ID {duplicate['Complaint ID']} with status {duplicate['Status']}.")
                        complaint_data = {
                            "Complaint ID": complaint_id,
                            "Status": status,
                            "Date Submitted": submission_date,
                            "Last Updated": last_updated,
                            "Estimated Repair Window": window,
                            "Predicted Completion Date": predicted_date,
                            "Responsible Department": responsible_dept,
                            "Full Name": full_name,
                            "Mobile Number": cleaned_mobile,
                            "Email": email if email else "Not provided",
                            "Address / Locality": address_locality,
                            "Road Name": road_name_cmp,
                            "Landmark": landmark if landmark else "Not provided",
                            "District": complaint_district,
                            "Mandal": complaint_mandal,
                            "Problem Type": st.session_state.problem_type or "Not Analyzed",
                            "Severity": st.session_state.severity or "Not Analyzed",
                            "Confidence": f"{st.session_state.confidence}%" if st.session_state.confidence else "Not Analyzed",
                            "Media Type": st.session_state.media_type if st.session_state.uploaded_file else "Not provided",
                            "Location Method": location_method,
                            "Maps Address": maps_address if maps_address else "Not provided",
                            "Google Maps Link": f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote_plus(maps_address)}" if maps_address else "Not provided",
                            "Complaint Letter": final_letter_text,
                        }
                        st.session_state.complaints.append(complaint_data)
                        desc_for_db = f"{complaint_data['Problem Type']} ({complaint_data['Severity']})"
                        location_for_db = f"{road_name_cmp}, {address_locality}"
                        add_complaint_to_db(full_name, cleaned_mobile, complaint_district, complaint_mandal, location_for_db, desc_for_db, st.session_state.severity or "Low", status=status)
                        st.success("Complaint submitted successfully.")
                        st.write(f"Complaint ID: **{complaint_id}**")
                        st.write(f"Predicted completion date: **{predicted_date}**")
                        st.session_state.letter_ready = False
                        st.session_state.complaint_letter_draft = ""
        st.markdown('</div>', unsafe_allow_html=True)

    # TAB 3 - Track complaint
    with tab3:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Track complaint")
        st.markdown("<p class='hero-sub'>Enter your Complaint ID to view status, responsible department, and predicted completion date (for this session).</p>", unsafe_allow_html=True)
        search_id = st.text_input("Enter Complaint ID")
        if search_id.strip():
            found = None
            for c in st.session_state.complaints:
                if c["Complaint ID"] == search_id.strip():
                    found = c
                    break
            if found:
                st.markdown('<div class="sub-card">', unsafe_allow_html=True)
                st.markdown(f"**Status:** {found['Status']}")
                st.markdown(f"**District / Mandal:** {found['District']} / {found['Mandal']}")
                st.markdown(f"**Date Submitted:** {found['Date Submitted']}")
                st.markdown(f"**Last Updated:** {found['Last Updated']}")
                st.markdown(f"**Responsible Department:** {found['Responsible Department']}")
                st.markdown(f"**Estimated Repair Window:** {found['Estimated Repair Window']}")
                st.markdown(f"**Predicted Completion Date:** {found['Predicted Completion Date']}")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("No complaint found with this ID (for this session).")
        st.markdown('</div>', unsafe_allow_html=True)

# -------- OFFICE DASHBOARD (3 TABS) --------
def office_dashboard_page():
    if not st.session_state.get("office_logged_in", False):
        st.warning("Please login as Office user to access this page.")
        if st.button("Go to Office Login"):
            go_to("office_login")
        return

    office_name = st.session_state.get("office_name", "Office User")
    office_district = st.session_state.get("office_district", "Unknown District")
    office_mandal = st.session_state.get("office_mandal", "Unknown Mandal")

    st.markdown(f"### Office Dashboard - {office_mandal}, {office_district}  \nWelcome, **{office_name}**")

    tab1, tab2, tab3 = st.tabs(["Complaints", "Road Details", "Contractor Details"])

    # TAB 1: COMPLAINTS
    with tab1:
        st.subheader("Complaints (Sorted by Severity)")
        complaints = get_complaints_for_mandal(office_district, office_mandal)
        if not complaints:
            st.info("No complaints for this mandal yet.")
        else:
            for (cid, cname, cmobile, loc, desc, sev, status, esc, created) in complaints:
                with st.expander(f"#{cid} | {severity_to_label(sev)} | {loc} | Status: {status}"):
                    st.write(f"**Citizen:** {cname} ({cmobile})")
                    st.write(f"**Location:** {loc}")
                    st.write(f"**Description:** {desc}")
                    st.write(f"**Severity:** {severity_to_label(sev)}")
                    st.write(f"**Filed on:** {created}")
                    st.write(f"**Escalated to District:** {'Yes' if esc else 'No'}")
        st.markdown("---")
        st.markdown("#### Update Complaint Status / Escalate")
        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            comp_id = st.number_input("Complaint ID", min_value=1, step=1, key="upd_cid")
        with col_b:
            if st.button("Mark Pending"):
                update_complaint_status(int(comp_id), "Pending")
                st.success("Status updated to Pending.")
        with col_c:
            if st.button("Mark In-Progress"):
                update_complaint_status(int(comp_id), "In-Progress")
                st.success("Status updated to In-Progress.")
        with col_d:
            if st.button("Mark Resolved"):
                update_complaint_status(int(comp_id), "Resolved")
                st.success("Status updated to Resolved.")
        if st.button("Escalate to District Collector"):
            escalate_complaint(int(comp_id))
            st.success("Complaint escalated to District.")

    # TAB 2: ROAD DETAILS
    with tab2:
        st.subheader("Road Details")
        st.markdown("##### Search Road (within your Mandal)")
        query = st.text_input("Enter Place / Road Name", key="road_search")
        if st.button("Search", key="road_search_btn"):
            if not query.strip():
                st.warning("Please enter a place or road name.")
            else:
                roads = search_road_by_place_for_mandal(query, office_district, office_mandal)
                if not roads:
                    st.info("No road records found for this query.")
                else:
                    for (rid, rname, place, contractor_name, budget, build_year, last_repair, notes) in roads:
                        with st.expander(f"{rname} ({place}) [ID: {rid}]"):
                            st.write(f"**Contractor:** {contractor_name or 'N/A'}")
                            st.write(f"**Budget Issued:** {budget or 'N/A'}")
                            st.write(f"**Build Year:** {build_year or 'N/A'}")
                            st.write(f"**Last Repair Year:** {last_repair or 'N/A'}")
                            if build_year:
                                age = datetime.now().year - int(build_year)
                                st.write(f"**Approx. Age:** {age} years")
                            st.write(f"**Repairs / Notes:** {notes or 'N/A'}")
        st.markdown("---")
        st.markdown("##### Add New Road (for your Mandal)")
        rname = st.text_input("Road Name", key="road_name")
        place = st.text_input("Place / Locality Name", key="road_place")
        contractors = get_all_contractors_for_mandal(office_district, office_mandal)
        contractor_options = ["None"] + [f"{cid} - {cname}" for cid, cname in contractors]
        selected = st.selectbox("Assign Contractor (optional)", contractor_options, key="road_contractor")
        contractor_id = None
        if selected != "None":
            try:
                contractor_id = int(selected.split(" - ")[0])
            except Exception:
                contractor_id = None
        col1, col2 = st.columns(2)
        with col1:
            budget = st.number_input("Budget (₹)", min_value=0.0, step=100000.0)
            build_year = st.number_input("Build Year", min_value=1950, max_value=datetime.now().year, step=1)
        with col2:
            last_repair_year = st.number_input("Last Repair Year", min_value=1950, max_value=datetime.now().year, step=1)
        notes = st.text_area("Repairs / Notes", key="road_notes")
        if st.button("Save Road", key="road_save_btn"):
            if not rname.strip() or not place.strip():
                st.warning("Please enter at least Road Name and Place.")
            else:
                add_road(rname, place, office_district, office_mandal, contractor_id, budget, build_year, last_repair_year, notes)
                st.success("Road details saved for this mandal.")

    # TAB 3: CONTRACTOR DETAILS
    with tab3:
        st.subheader("Contractor Details")
        st.markdown("##### Add New Contractor (for your Mandal)")
        c_name = st.text_input("Contractor Name", key="c_name")
        c_firm = st.text_input("Firm Name", key="c_firm")
        c_mobile = st.text_input("Mobile", key="c_mobile")
        c_email = st.text_input("Email", key="c_email")
        c_address = st.text_area("Address", key="c_address")
        if st.button("Save Contractor", key="c_save_btn"):
            if not c_name.strip():
                st.warning("Contractor name is required.")
            else:
                add_contractor(c_name, c_firm, c_mobile, c_email, office_district, office_mandal, c_address)
                st.success("Contractor saved for this mandal.")
        st.markdown("---")
        st.markdown("##### Search Contractor (Name / Firm / ID)")
        term = st.text_input("Search term", key="c_search_term")
        if st.button("Search Contractor", key="c_search_btn"):
            if not term.strip():
                st.warning("Please type something to search.")
            else:
                results = search_contractor(term, office_district, office_mandal)
                if not results:
                    st.info("No contractor found for this mandal.")
                else:
                    for (cid, cname, cfirm, cmobile, cemail, cdist, cmand, caddr) in results:
                        with st.expander(f"{cid} - {cname} ({cfirm or 'No firm'})"):
                            st.write(f"**Mobile:** {cmobile or 'N/A'}")
                            st.write(f"**Email:** {cemail or 'N/A'}")
                            st.write(f"**District:** {cdist or 'N/A'}")
                            st.write(f"**Mandal:** {cmand or 'N/A'}")
                            st.write(f"**Address:** {caddr or 'N/A'}")

# ----- RESET TOKEN + DEMO MAIL (used above) -----
def generate_reset_token(length: int = 8) -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))

def send_reset_email_demo(email: str, token: str):
    reset_link = f"https://your-app-domain.com/reset-password?email={email}&token={token}"
    st.success(f"A reset password link has been (demo) sent to: {email}")
    st.info(f"Demo reset link: {reset_link}")

# ---------------- MAIN APP RUN ----------------
def main():
    init_db()
    page = st.session_state.page
    # Use bg.jpg for landing, bg5.jpg for other public pages
    if page == "interface":
        set_background("bg.jpg")
    else:
        set_background("bg5.jpg")
    if page == "interface":
        interface_page()
    elif page == "home":
        home_page()
    elif page == "office_login":
        office_login_page()
    elif page == "office_signup":
        office_signup_page()
    elif page == "citizen_login":
        citizen_login_page()
    elif page == "citizen_signup":
        citizen_signup_page()
    elif page == "district_login":
        district_login_page()
    elif page == "district_dashboard":
        district_dashboard_page()
    elif page == "district_signup":
        district_signup_page()
    elif page == "office_dashboard":
        office_dashboard_page()
    elif page == "citizen_dashboard":
        citizen_dashboard_page()

if __name__ == "__main__":
    main()
