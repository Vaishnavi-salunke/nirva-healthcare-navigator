
import streamlit as st
import pandas as pd
import numpy as np

from utils.hospital_card import render_hospital_card

from utils.insurance_engine import (
    calculate_insurance_score,
    get_insurance_badges
)


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Nirva — CareRoute AI",
    page_icon="🏥",
    layout="wide"
)

# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():
    return pd.read_csv("data/hospital_data.csv")

df = load_data()

# =========================================================
# CLEAN COLUMN NAMES
# =========================================================

df.columns = (
    df.columns
    .str.strip()
    .str.replace("\n", " ")
    .str.replace("  ", " ")
)
# =========================================================
# CSS
# =========================================================

st.markdown("""
<style>

html, body, [class*="css"] {
    font-family: 'Segoe UI', sans-serif;
}

.main {
    background: linear-gradient(135deg,#eef4ff,#f8fbff);
}

/* HERO SECTION */

.hero {
    background: linear-gradient(135deg,#0f172a,#1e3a8a);
    padding: 45px;
    border-radius: 25px;
    color: white;
    margin-bottom: 30px;
    box-shadow: 0px 8px 25px rgba(0,0,0,0.15);
    animation: fadeIn 1s ease-in;
}

.hero h1 {
    font-size: 52px;
    margin-bottom: 10px;
}

.hero p {
    font-size: 18px;
    color: #dbeafe;
}

/* HOSPITAL CARDS */

.hospital-card {
    background: rgba(255,255,255,0.85);
    backdrop-filter: blur(10px);
    padding:18px 22px;
    border-radius: 22px;
    margin-bottom: 18px;
    box-shadow: 0px 6px 18px rgba(0,0,0,0.08);
    border-left: 6px solid #2563eb;
    animation: fadeInUp 0.5s ease-in;
    transition: 0.3s ease;
}

.hospital-card:hover {
    transform: translateY(-5px);
    box-shadow: 0px 10px 28px rgba(0,0,0,0.12);
}

.badge {
    padding: 6px 12px;
    border-radius: 999px;
    background: #dbeafe;
    color: #1e3a8a;
    font-size: 13px;
    font-weight: bold;
    display: inline-block;
    margin-right: 8px;
    margin-top: 8px;
}

/* =======================================================
ANIMATED NAVIGATION BUTTONS
======================================================= */

.stButton > button {

width:100%;
border-radius:22px;
height:72px;
border:none;

background:linear-gradient(
135deg,
#2563eb,
#1d4ed8
);

color:white;
font-size:24px;
font-weight:700;

transition:all 0.35s ease;

box-shadow:
0px 8px 18px rgba(37,99,235,0.28);

animation:buttonFade 0.8s ease;

position:relative;
overflow:hidden;

}

/* HOVER EFFECT */

.stButton > button:hover {

transform:
translateY(-6px)
scale(1.04);

box-shadow:
0px 14px 30px rgba(37,99,235,0.42);

background:linear-gradient(
135deg,
#3b82f6,
#2563eb
);

}

/* CLICK EFFECT */

.stButton > button:active {

transform:scale(0.97);

}

/* GLOW ANIMATION */

.stButton > button::before {

content:"";

position:absolute;
top:0;
left:-100%;

width:100%;
height:100%;

background:linear-gradient(
90deg,
transparent,
rgba(255,255,255,0.25),
transparent
);

transition:0.6s;

}

/* SHINE EFFECT */

.stButton > button:hover::before {

left:100%;

}

/* ENTRY ANIMATION */

@keyframes buttonFade {

from {

opacity:0;
transform:translateY(18px);

}

to {

opacity:1;
transform:translateY(0px);

}

}

/* ANIMATIONS */

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(20px);
    }

    to {
        opacity: 1;
        transform: translateY(0px);
    }
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(15px);
    }

    to {
        opacity: 1;
        transform: translateY(0px);
    }
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# DATA CLEANING
# =========================================================

numeric_cols = [
    "Number of Beds in facility type",
    "Number of Doctors / Physicians",
    "Number of Nurses",
    "Count of Ambulance"
]

for col in numeric_cols:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

    df[col] = df[col].fillna(0)

# =========================================================
# MOCK PUNE COORDINATES
# =========================================================

np.random.seed(42)

df["Latitude"] = np.random.uniform(
    18.45,
    18.65,
    len(df)
)

df["Longitude"] = np.random.uniform(
    73.75,
    73.95,
    len(df)
)   

# =========================================================
# SCORES
# =========================================================

df["Healthcare Score"] = (
    df["Number of Beds in facility type"] * 0.35
    + df["Number of Doctors / Physicians"] * 0.30
    + df["Number of Nurses"] * 0.20
    + df["Count of Ambulance"] * 0.15
)

df["Emergency Score"] = (
    df["Count of Ambulance"] * 0.4
    + df["Number of Beds in facility type"] * 0.3
    + df["Number of Doctors / Physicians"] * 0.3
)

# =========================================================
# SPECIALIZATION
# =========================================================

df["Specialization"] = np.select(
    [
        df["Facility Name"].str.contains(
            "maternity",
            case=False,
            na=False
        ),

        df["Facility Name"].str.contains(
            "dental",
            case=False,
            na=False
        ),

        df["Facility Name"].str.contains(
            "eye",
            case=False,
            na=False
        )
    ],

    [
        "Maternity",
        "Dental",
        "Eye Care"
    ],

    default="General Medicine"
)
# =========================================================
# USER LOCATION AREAS
# =========================================================

user_locations = {

    "Shivajinagar": (18.5308, 73.8475),

    "Kothrud": (18.5074, 73.8077),

    "Hadapsar": (18.5089, 73.9260),

    "Baner": (18.5590, 73.7868),

    "Wakad": (18.5975, 73.7898),

    "Viman Nagar": (18.5679, 73.9143),

    "Hinjewadi": (18.5912, 73.7389),

    "Aundh": (18.5590, 73.8077)

}

# =========================================================
# INSURANCE
# =========================================================

insurance_companies = [
    "Star Health",
    "HDFC Ergo",
    "ICICI Lombard",
    "Care Health",
    "Niva Bupa"
]

# =========================================================
# SYMPTOMS
# =========================================================

symptom_mapping = {
    "fever": ["General Medicine"],
    "cold": ["General Medicine"],
    "cough": ["General Medicine"],
    "vomiting": ["General Medicine"],
    "pregnancy": ["Maternity"],
    "delivery": ["Maternity"],
    "tooth pain": ["Dental"],
    "eye pain": ["Eye Care"]
}

# =========================================================
# DETECT SYMPTOM
# =========================================================

def detect_symptom(user_text):

    user_text = user_text.lower()

    for symptom in symptom_mapping:

        if symptom in user_text:
            return symptom

    return None
# =========================================================
# DISTANCE CALCULATION
# =========================================================

from math import radians, sin, cos, sqrt, atan2

def calculate_distance(

    user_lat,
    user_lon,

    hospital_lat,
    hospital_lon
):

    R = 6371

    dlat = radians(
        hospital_lat - user_lat
    )

    dlon = radians(
        hospital_lon - user_lon
    )

    a = (
        sin(dlat / 2) ** 2
        +
        cos(radians(user_lat))
        *
        cos(radians(hospital_lat))
        *
        sin(dlon / 2) ** 2
    )

    c = 2 * atan2(
        sqrt(a),
        sqrt(1 - a)
    )

    return round(R * c, 2)

# =========================================================
# RECOMMEND FUNCTION
# =========================================================

def recommend_hospitals(symptom, hospital_type):

    required_specialization = symptom_mapping[symptom]

    filtered_df = df[
        df["Specialization"].isin(
            required_specialization
        )
    ]

    filtered_df = filtered_df[
        filtered_df["Class : (Public / Private)"]
        .str.lower()
        == hospital_type.lower()
    ]

    recommended = filtered_df.sort_values(
        by="Healthcare Score",
        ascending=False
    )

    return recommended.head(8)

# =========================================================
# MODERN HERO SECTION
# =========================================================

st.markdown("""

<style>

/* ======================================================
HERO CONTAINER
====================================================== */

.hero-container {

background:
linear-gradient(
135deg,
#020817,
#071739,
#0f172a
);

border-radius:38px;

padding:55px;

margin-top:15px;
margin-bottom:45px;

position:relative;

overflow:hidden;

box-shadow:
0px 15px 45px rgba(0,0,0,0.22);

animation:heroFade 1s ease;

}

/* ======================================================
GLOW EFFECTS
====================================================== */

.hero-glow1 {

position:absolute;

width:300px;
height:300px;

background:#2563eb;

filter:blur(140px);

opacity:0.18;

top:-80px;
right:-60px;

animation:floatGlow 7s ease-in-out infinite;

}

.hero-glow2 {

position:absolute;

width:240px;
height:240px;

background:#60a5fa;

filter:blur(120px);

opacity:0.12;

bottom:-60px;
left:-40px;

animation:floatGlow 9s ease-in-out infinite;

}

/* ======================================================
CONTENT LAYOUT
====================================================== */

.hero-flex {

display:flex;

justify-content:space-between;
align-items:center;

gap:50px;

flex-wrap:wrap;

position:relative;
z-index:2;

}

/* ======================================================
APP NAME FRAME
====================================================== */

.name-frame {

display:inline-block;

padding:22px 38px;

border-radius:24px;

background:
rgba(255,255,255,0.08);

backdrop-filter:blur(12px);

border:
1px solid rgba(255,255,255,0.14);

margin-bottom:28px;

animation:floatCard 4s ease-in-out infinite;

}

.name-frame h1 {

font-size:78px;

font-weight:900;

color:white;

margin:0;

letter-spacing:-2px;

line-height:1.1;

}

/* ======================================================
TAGLINE
====================================================== */

.hero-tagline {

font-size:34px;

font-weight:700;

color:#dbeafe;

margin-bottom:26px;

line-height:1.5;

}

/* ======================================================
DESCRIPTION
====================================================== */

.hero-description {

font-size:22px;

line-height:1.9;

color:#dbeafe;

max-width:850px;

margin-bottom:34px;

}

/* ======================================================
BADGES
====================================================== */

.hero-badges {

display:flex;

gap:16px;

flex-wrap:wrap;

}

.hero-badge {

padding:14px 24px;

border-radius:999px;

background:rgba(255,255,255,0.13);

backdrop-filter:blur(10px);

color:white;

font-size:17px;

font-weight:700;

transition:0.35s ease;

border:1px solid rgba(255,255,255,0.08);

}

.hero-badge:hover {

transform:translateY(-5px);

background:rgba(255,255,255,0.20);

}

/* ======================================================
IMAGE
====================================================== */

.hero-image {

animation:floatImage 4s ease-in-out infinite;

filter:drop-shadow(
0px 18px 30px rgba(0,0,0,0.28)
);

}

/* ======================================================
ANIMATIONS
====================================================== */

@keyframes heroFade {

from {

opacity:0;
transform:translateY(40px);

}

to {

opacity:1;
transform:translateY(0px);

}

}

@keyframes floatImage {

0% {

transform:translateY(0px);

}

50% {

transform:translateY(-16px);

}

100% {

transform:translateY(0px);

}

}

@keyframes floatCard {

0% {

transform:translateY(0px);

}

50% {

transform:translateY(-10px);

}

100% {

transform:translateY(0px);

}

}

@keyframes floatGlow {

0% {

transform:translateY(0px);

}

50% {

transform:translateY(-20px);

}

100% {

transform:translateY(0px);

}

}

</style>

<div class="hero-container">

<div class="hero-glow1"></div>
<div class="hero-glow2"></div>

<div class="hero-flex">

<!-- LEFT -->

<div style="flex:1; min-width:600px;">

<div class="name-frame">

<h1>
🏥 Nirva — CareRoute AI
</h1>

</div>

<div class="hero-tagline">

Smart Emergency &
Hospital Navigation

</div>

<div class="hero-description">

AI-powered hospital recommendation platform
for smarter healthcare decisions,
emergency prioritization,
insurance-aware recommendations,
and intelligent urban healthcare navigation.

</div>

<div class="hero-badges">

<div class="hero-badge">
🚑 Emergency Prioritization
</div>

<div class="hero-badge">
🛡 Insurance Intelligence
</div>

<div class="hero-badge">
🏥 Smart Hospital Matching
</div>

<div class="hero-badge">
🤖 AI Recommendation Engine
</div>

</div>

</div>

<!-- RIGHT -->

<div style="
flex:1;
display:flex;
justify-content:center;
">

<img
class="hero-image"
src="https://cdn-icons-png.flaticon.com/512/2785/2785544.png"
width="340"
/>

</div>

</div>

</div>

""", unsafe_allow_html=True)
# =========================================================
# NAVIGATION
# =========================================================

st.markdown("<br>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:

    home = st.button(
        "🏠 Home",
        use_container_width=True
    )

with col2:

    hospital_page = st.button(
        "🏥 Find Hospitals",
        use_container_width=True
    )

with col3:

    emergency = st.button(
        "🚑 Emergency",
        use_container_width=True
    )

with col4:

    analytics = st.button(
        "📊 Analytics",
        use_container_width=True
    )

# =========================================================
# SESSION STATE
# =========================================================

if "page" not in st.session_state:

    st.session_state.page = "home"

if "recommendations" not in st.session_state:

    st.session_state.recommendations = None
if home:

    st.session_state.page = "home"

if hospital_page:

    st.session_state.page = "hospital"

if emergency:

    st.session_state.page = "emergency"

if analytics:

    st.session_state.page = "analytics"

page = st.session_state.page
# =========================================================
# HOME
# =========================================================

if page == "home":

    st.markdown("""

<style>

.home-title {

text-align:center;
animation:fadeUp 1s ease;

}

.home-title h1 {

font-size:68px;
font-weight:900;
color:#0f172a;
margin-bottom:12px;
letter-spacing:-2px;

}

.home-title h2 {

font-size:42px;
font-weight:700;
color:#1e3a8a;
margin-bottom:28px;

}

.home-title p {

font-size:24px;
color:#475569;
line-height:1.8;
max-width:950px;
margin:auto;

}

@keyframes fadeUp {

from {

opacity:0;
transform:translateY(35px);

}

to {

opacity:1;
transform:translateY(0px);

}

}

</style>

<div class="home-title">

<h1>
🏥 Welcome to Nirva
</h1>

<h2>
Smart Urban Healthcare Intelligence
</h2>

<p>

Nirva helps users discover suitable hospitals,
prioritize emergency-ready healthcare facilities,
analyze healthcare accessibility,
and receive AI-powered healthcare recommendations
through intelligent healthcare navigation.

</p>

</div>

""", unsafe_allow_html=True)
# =========================================================
# FIND HOSPITALS
# =========================================================

elif page == "hospital":

    st.subheader("Find Hospitals")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        hospital_type = st.selectbox(
            "🏥 Hospital Type",
            ["Public", "Private"]
        )

    with col2:

        insurance_provider = st.selectbox(
            "🛡 Insurance Provider",
            insurance_companies
        )

    with col3:

        quick_symptom = st.selectbox(
            "⚡ Quick Symptoms",

            [
                "fever",
                "cold",
                "cough",
                "vomiting",
                "pregnancy",
                "delivery",
                "tooth pain",
                "eye pain"
            ]
        )

        with col4:
           selected_location = st.selectbox(
               "📍 Your Location",
               list(user_locations.keys())
        )

    user_text = st.text_input(
        "🩺 Describe your symptoms",
        value=quick_symptom
    )

    if st.button("🔍 Find Best Hospitals"):

        symptom = detect_symptom(user_text)

        if symptom is None:

            st.error("Symptom not detected")

        else:

            recommendations = recommend_hospitals(
                symptom,
                hospital_type
            )
            # =====================================================
            # USER LOCATION COORDINATES
            # =====================================================

            user_lat = user_locations[
               selected_location
            ][0]

            user_lon = user_locations[
                selected_location
            ][1]
            # DISTANCE CALCULATION
            # =====================================================

            recommendations["Distance (KM)"] = recommendations.apply(

               lambda row:
               calculate_distance(

                    user_lat,
                    user_lon,

                    row["Latitude"],
                    row["Longitude"]
                ),

                axis=1
            )
            # =====================================================
            # SORT NEAREST HOSPITALS
            # =====================================================

            # =====================================================
            # SMART NEARBY AI SCORE
            # =====================================================

            recommendations["Nearby AI Score"] = (

                recommendations["Healthcare Score"] * 0.45

                +

                recommendations["Emergency Score"] * 0.30

                +

                (100 - recommendations["Distance (KM)"]) * 0.25
            )
            # =====================================================
            # FINAL SORTING
            # =====================================================

            recommendations = recommendations.sort_values(
                by="Nearby AI Score",
                ascending=False
            ) 



            st.markdown("## Recommended Hospitals")

            for _, row in recommendations.iterrows():

                # =====================================================
                # INSURANCE SCORING
                # =====================================================

                insurance_score, insurance_reasons = calculate_insurance_score(
                    hospital_name=row["Facility Name"],
                    provider=insurance_provider,
                    emergency=False,
                    cashless=True
                )

                insurance_badges = get_insurance_badges(
                    insurance_score
                )

                # =====================================================
                # FINAL AI SCORE
                # =====================================================

                final_ai_score = round(
                    (
                        row["Healthcare Score"] * 0.5
                        + row["Emergency Score"] * 0.3
                        + insurance_score * 0.2
                    ),
                    2
                )
                # =====================================================
                # GOOGLE MAPS NAVIGATION
                # =====================================================

                latitude = row["Latitude"]
                longitude = row["Longitude"]

                maps_url = f"""
                https://www.google.com/maps/dir/?api=1&destination={latitude},{longitude}
                """

                # =====================================================
                # HOSPITAL CARD
                # =====================================================
                render_hospital_card(
                   row,
                   final_ai_score,
                   insurance_score
                )
                
                
                # =====================================================
                # NAVIGATION BUTTON
                # =====================================================

                st.link_button(
                    "🧭 Navigate to Hospital",
                    maps_url,
                    use_container_width=True
                )

                # =====================================================
                # INSURANCE BADGES
                # =====================================================

                badge_cols = st.columns(
                    max(len(insurance_badges), 1)
                )

                for col, badge in zip(
                    badge_cols,
                    insurance_badges
                ):

                    with col:

                        st.markdown(
                            f"""
                            <div style="
                                background:rgba(37,99,235,0.08);
                                padding:10px;
                                border-radius:12px;
                                text-align:center;
                                font-weight:600;
                                margin-bottom:12px;
                            ">
                                {badge}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                # =====================================================
                # INSURANCE EXPLANATION
                # =====================================================

                with st.expander(
                    f"💳 Why Insurance Match for {row['Facility Name']}?"
                ):

                    for reason in insurance_reasons:

                        st.write(f"✔ {reason}")

                st.markdown("<br>", unsafe_allow_html=True)

# =========================================================
# EMERGENCY PAGE
# =========================================================

elif page == "emergency":

    st.subheader("🚨 Critical Emergency Hospitals")

    st.markdown("""

    Hospitals below are prioritized based on:
    - ambulance readiness
    - doctor availability
    - emergency handling capability
    - hospital infrastructure

    """)

    emergency_df = df.sort_values(
        by="Emergency Score",
        ascending=False
    ).head(6)

    for _, row in emergency_df.iterrows():

        st.markdown(
            f"""

            <div class="hospital-card">

            <h3>{row["Facility Name"]}</h3>

            <div class="badge">
            🚨 Emergency Score:
            {round(row["Emergency Score"],2)}
            </div>

            <div class="badge">
            🚑 Ambulances:
            {row["Count of Ambulance"]}
            </div>

            <div class="badge">
            👨‍⚕ Doctors:
            {row["Number of Doctors / Physicians"]}
            </div>

            <div class="badge">
            📍 {row["Zone Name"]}
            </div>

            <br><br>

            <b>Why Recommended?</b>

            <ul>
            <li>High emergency handling capacity</li>
            <li>Strong ambulance support</li>
            <li>Advanced healthcare readiness</li>
            </ul>

            </div>

            """,

            unsafe_allow_html=True
        )

# =========================================================
# ANALYTICS PAGE
# =========================================================

elif page == "analytics":

    st.subheader("📊 Healthcare Analytics Dashboard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Hospitals",
            len(df)
        )

    with col2:
        st.metric(
            "Public Hospitals",

            len(
                df[
                    df["Class : (Public / Private)"]
                    .str.lower()
                    == "public"
                ]
            )
        )

    with col3:
        st.metric(
            "Private Hospitals",

            len(
                df[
                    df["Class : (Public / Private)"]
                    .str.lower()
                    == "private"
                ]
            )
        )

    st.markdown("### 🚑 Top Emergency Hospitals")

    top_emergency = df.nlargest(
        10,
        "Emergency Score"
    )[
        [
            "Facility Name",
            "Emergency Score"
        ]
    ]

    st.bar_chart(
        top_emergency.set_index(
            "Facility Name"
        )
    )

    st.markdown("### 🏥 Healthcare Capacity")

    top_healthcare = df.nlargest(
        10,
        "Healthcare Score"
    )[
        [
            "Facility Name",
            "Healthcare Score"
        ]
    ]

    st.bar_chart(
        top_healthcare.set_index(
            "Facility Name"
        )
    )

# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "Nirva — CareRoute AI | AI-Powered Urban Healthcare Intelligence Platform"
)
