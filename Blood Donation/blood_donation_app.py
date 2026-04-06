"""
🩸 Blood Donation Awareness & Registration System
A Streamlit web application for blood donor registration and awareness.
"""

import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, datetime
import re

# ─────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="BloodConnect – Donate Life",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CUSTOM CSS  (warm crimson + ivory palette)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Root Variables ── */
:root {
    --crimson:   #C0392B;
    --crimson-d: #922B21;
    --crimson-l: #F1948A;
    --ivory:     #FDF6EC;
    --warm-gray: #6B5B4E;
    --card-bg:   #FFFFFF;
    --shadow:    0 4px 24px rgba(192,57,43,0.10);
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--ivory);
    color: #2C2218;
}

/* ── Hero Banner ── */
.hero {
    background: linear-gradient(135deg, var(--crimson-d) 0%, var(--crimson) 60%, #E74C3C 100%);
    border-radius: 20px;
    padding: 52px 48px 44px;
    margin-bottom: 36px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 40px rgba(146,43,33,0.30);
}
.hero::after {
    content: "🩸";
    font-size: 160px;
    position: absolute;
    right: 40px;
    top: -10px;
    opacity: 0.12;
    pointer-events: none;
}
.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    font-weight: 900;
    color: #FFFFFF;
    margin: 0 0 12px;
    line-height: 1.15;
}
.hero p {
    font-size: 1.1rem;
    color: rgba(255,255,255,0.88);
    max-width: 640px;
    line-height: 1.65;
    margin: 0;
}

/* ── Section Heading ── */
.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: 1.65rem;
    font-weight: 700;
    color: var(--crimson-d);
    border-left: 5px solid var(--crimson);
    padding-left: 14px;
    margin: 36px 0 20px;
}

/* ── Stat Cards ── */
.stat-row { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 28px; }
.stat-card {
    flex: 1; min-width: 150px;
    background: var(--card-bg);
    border-radius: 14px;
    padding: 22px 18px;
    text-align: center;
    box-shadow: var(--shadow);
    border-top: 4px solid var(--crimson);
}
.stat-card .num {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    font-weight: 900;
    color: var(--crimson);
}
.stat-card .lbl { font-size: 0.82rem; color: var(--warm-gray); margin-top: 4px; }

/* ── Benefit Cards ── */
.benefit-grid { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 28px; }
.benefit-card {
    flex: 1; min-width: 200px;
    background: var(--card-bg);
    border-radius: 14px;
    padding: 22px 18px;
    box-shadow: var(--shadow);
    transition: transform .2s;
}
.benefit-card:hover { transform: translateY(-4px); }
.benefit-card .icon { font-size: 1.8rem; margin-bottom: 8px; }
.benefit-card h4 { font-weight: 600; margin: 0 0 6px; font-size: 1rem; }
.benefit-card p  { font-size: 0.87rem; color: var(--warm-gray); margin: 0; line-height: 1.5; }

/* ── Form Card ── */
.form-card {
    background: var(--card-bg);
    border-radius: 18px;
    padding: 36px 32px;
    box-shadow: var(--shadow);
    border: 1px solid rgba(192,57,43,0.10);
    margin-bottom: 32px;
}

/* ── Streamlit widget overrides ── */
div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] > div,
div[data-testid="stNumberInput"] input {
    border-radius: 10px !important;
    border: 1.5px solid #E8D5D0 !important;
    background: #FDFAF8 !important;
    font-family: 'DM Sans', sans-serif !important;
}
div[data-testid="stTextInput"] input:focus,
div[data-testid="stSelectbox"] > div:focus-within {
    border-color: var(--crimson) !important;
    box-shadow: 0 0 0 3px rgba(192,57,43,0.12) !important;
}

/* ── Submit button ── */
div[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, var(--crimson) 0%, var(--crimson-d) 100%) !important;
    color: white !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.05rem !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 14px 40px !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: opacity .2s !important;
    box-shadow: 0 4px 16px rgba(192,57,43,0.35) !important;
}
div[data-testid="stFormSubmitButton"] button:hover { opacity: 0.88 !important; }

/* ── Donor table ── */
.donors-table { border-radius: 14px; overflow: hidden; box-shadow: var(--shadow); }

/* ── Footer ── */
.footer {
    text-align: center;
    color: var(--warm-gray);
    font-size: 0.85rem;
    padding: 28px 0 12px;
    border-top: 1px solid rgba(0,0,0,0.07);
    margin-top: 40px;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# DATABASE SETUP (SQLite)
# ─────────────────────────────────────────────
def get_connection():
    """Create / connect to the local SQLite database."""
    conn = sqlite3.connect("blood_donors.db", check_same_thread=False)
    return conn

def init_db():
    """Create the donors table if it does not exist."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name       TEXT    NOT NULL,
            age             INTEGER NOT NULL,
            blood_group     TEXT    NOT NULL,
            phone           TEXT    NOT NULL,
            city            TEXT    NOT NULL,
            last_donation   TEXT,
            registered_at   TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def insert_donor(full_name, age, blood_group, phone, city, last_donation):
    """Insert a new donor record into the database."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO donors (full_name, age, blood_group, phone, city, last_donation, registered_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        full_name, age, blood_group, phone, city,
        str(last_donation) if last_donation else None,
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))
    conn.commit()
    conn.close()

def fetch_donors():
    """Return all registered donors as a DataFrame."""
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT full_name AS 'Name', age AS 'Age', blood_group AS 'Blood Group', "
        "phone AS 'Phone', city AS 'City', last_donation AS 'Last Donation', "
        "registered_at AS 'Registered At' FROM donors ORDER BY id DESC",
        conn
    )
    conn.close()
    return df

def count_donors():
    conn = get_connection()
    cur = conn.execute("SELECT COUNT(*) FROM donors")
    n = cur.fetchone()[0]
    conn.close()
    return n

# Initialise DB on startup
init_db()


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
BLOOD_GROUPS = ["A+", "A−", "B+", "B−", "AB+", "AB−", "O+", "O−"]

def validate_phone(phone: str) -> bool:
    """Accept 10-digit Indian or international formats."""
    return bool(re.fullmatch(r"[\+]?[0-9\s\-]{7,15}", phone.strip()))


# ─────────────────────────────────────────────
# HERO SECTION
# ─────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>BloodConnect 🩸</h1>
  <p>
    Every two seconds, someone in India needs blood. A single donation — which takes less than 15 minutes —
    can save up to three lives. Join thousands of heroes who give the gift of life.
    Register today and be someone's reason to survive.
  </p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# KEY STATISTICS
# ─────────────────────────────────────────────
total = count_donors()
st.markdown("""
<div class="stat-row">
  <div class="stat-card">
    <div class="num">4.5M</div>
    <div class="lbl">People need blood transfusions each year in India</div>
  </div>
  <div class="stat-card">
    <div class="num">3</div>
    <div class="lbl">Lives saved by a single blood donation</div>
  </div>
  <div class="stat-card">
    <div class="num">56 days</div>
    <div class="lbl">Minimum wait between whole-blood donations</div>
  </div>
  <div class="stat-card">
    <div class="num">38%</div>
    <div class="lbl">Of the population is eligible to donate — but only 6.8% does</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# TWO-COLUMN LAYOUT: Form  |  Awareness
# ─────────────────────────────────────────────
col_form, col_info = st.columns([3, 2], gap="large")

# ── LEFT: REGISTRATION FORM ──────────────────
with col_form:
    st.markdown('<div class="section-heading">📋 Donor Registration</div>', unsafe_allow_html=True)
    st.markdown('<div class="form-card">', unsafe_allow_html=True)

    with st.form("donor_form", clear_on_submit=True):

        # Full Name
        full_name = st.text_input("Full Name *", placeholder="e.g. Priya Sharma")

        # Age + Blood Group on same row
        c1, c2 = st.columns(2)
        with c1:
            age = st.number_input("Age *", min_value=1, max_value=120, value=25, step=1)
        with c2:
            blood_group = st.selectbox("Blood Group *", ["— Select —"] + BLOOD_GROUPS)

        # Phone + City
        c3, c4 = st.columns(2)
        with c3:
            phone = st.text_input("Phone Number *", placeholder="+91 98765 43210")
        with c4:
            city = st.text_input("City *", placeholder="e.g. Hyderabad")

        # Last donation (optional)
        last_donation = st.date_input(
            "Last Donation Date (optional)",
            value=None,
            min_value=date(2000, 1, 1),
            max_value=date.today(),
            help="Leave blank if you have never donated before.",
        )

        # Age eligibility feedback (live, before submit)
        if age < 18:
            st.warning("⚠️  Donors must be at least **18 years old**.")
        elif age > 65:
            st.warning("⚠️  Donors above 65 years are generally not eligible.")
        else:
            st.success("✅  You are in the eligible age range (18–65).")

        submitted = st.form_submit_button("🩸 Register as Donor")

    st.markdown('</div>', unsafe_allow_html=True)

    # ── FORM SUBMISSION LOGIC ──
    if submitted:
        errors = []

        if not full_name.strip():
            errors.append("Full Name is required.")
        if age < 18 or age > 65:
            errors.append("Age must be between 18 and 65.")
        if blood_group == "— Select —":
            errors.append("Please select a Blood Group.")
        if not phone.strip():
            errors.append("Phone Number is required.")
        elif not validate_phone(phone):
            errors.append("Enter a valid phone number (7–15 digits).")
        if not city.strip():
            errors.append("City is required.")
        # Prevent re-donation too soon
        if last_donation and last_donation > date.today():
            errors.append("Last donation date cannot be in the future.")

        if errors:
            for err in errors:
                st.error(f"❌  {err}")
        else:
            insert_donor(full_name.strip(), age, blood_group, phone.strip(), city.strip(), last_donation)
            st.balloons()
            st.success(
                f"🎉 **Thank you, {full_name.strip()}!** You have been successfully registered as a blood donor. "
                "Our team may contact you when your blood type is needed. You are a hero! 💪"
            )


# ── RIGHT: AWARENESS SECTION ─────────────────
with col_info:
    st.markdown('<div class="section-heading">💡 Why Donate?</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="benefit-grid">
      <div class="benefit-card">
        <div class="icon">❤️</div>
        <h4>Saves Lives</h4>
        <p>One donation can help up to three patients — accident victims, cancer patients, and newborns.</p>
      </div>
      <div class="benefit-card">
        <div class="icon">🔬</div>
        <h4>Free Health Check</h4>
        <p>Before each donation you get a mini health screening — blood pressure, haemoglobin, and pulse — at no cost.</p>
      </div>
    </div>
    <div class="benefit-grid">
      <div class="benefit-card">
        <div class="icon">🫀</div>
        <h4>Heart Health</h4>
        <p>Regular donation reduces iron overload, lowering the risk of heart attacks and cardiovascular disease.</p>
      </div>
      <div class="benefit-card">
        <div class="icon">🧬</div>
        <h4>New Blood Cells</h4>
        <p>Your body replenishes the donated red cells within 56 days, stimulating fresh cell production.</p>
      </div>
    </div>
    <div class="benefit-grid">
      <div class="benefit-card">
        <div class="icon">🏅</div>
        <h4>Community Hero</h4>
        <p>You become a vital safety net for your community. Blood has no substitute — only you can give it.</p>
      </div>
      <div class="benefit-card">
        <div class="icon">😊</div>
        <h4>Feel Good</h4>
        <p>Studies show donors experience a sense of well-being and reduced stress after giving blood.</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Key eligibility criteria
    st.markdown('<div class="section-heading">✅ Eligibility at a Glance</div>', unsafe_allow_html=True)
    criteria = {
        "🎂 Age": "18 – 65 years",
        "⚖️ Weight": "At least 50 kg",
        "💉 Haemoglobin": "≥ 12.5 g/dL",
        "🩺 Health": "No chronic illness or recent infection",
        "🗓️ Frequency": "Once every 56 days (whole blood)",
        "🚫 Excluded": "Pregnancy, recent surgery, or tattoo < 6 months",
    }
    for k, v in criteria.items():
        st.markdown(f"**{k}** &nbsp; {v}")


# ─────────────────────────────────────────────
# REGISTERED DONORS TABLE
# ─────────────────────────────────────────────
st.markdown('<div class="section-heading">🏥 Registered Donors</div>', unsafe_allow_html=True)

donors_df = fetch_donors()
if donors_df.empty:
    st.info("No donors registered yet. Be the first — fill in the form above! 🩸")
else:
    st.caption(f"Showing **{len(donors_df)}** registered donor(s)  •  Most recent first")

    # Search / filter by blood group
    filter_bg = st.selectbox(
        "Filter by Blood Group",
        ["All"] + BLOOD_GROUPS,
        label_visibility="collapsed",
    )
    display_df = donors_df if filter_bg == "All" else donors_df[donors_df["Blood Group"] == filter_bg]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    # Download CSV
    csv = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️  Download as CSV",
        data=csv,
        file_name="blood_donors.csv",
        mime="text/csv",
    )


# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<div class="footer">
  Made with ❤️ for a healthier India &nbsp;|&nbsp; BloodConnect 🩸 &nbsp;|&nbsp;
  In case of emergency call <strong>104</strong> (National Blood Helpline)
</div>
""", unsafe_allow_html=True)
