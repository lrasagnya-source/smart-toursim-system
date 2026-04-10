import streamlit as st
import numpy as np
import pandas as pd
import time
import base64

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Smart Tourist Safety System",
    page_icon="🛡️",
    layout="wide"
)

# ---------------- BACKGROUND IMAGE ----------------
def set_bg(image_file):
    with open(image_file, "rb") as f:
        data = f.read()
    encoded = base64.b64encode(data).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

set_bg("background.jpg")

# ---------------- SESSION STATE ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "login"
if "tracking" not in st.session_state:
    st.session_state.tracking = False
if "movement" not in st.session_state:
    st.session_state.movement = []
if "idle_time" not in st.session_state:
    st.session_state.idle_time = 0
if "alert" not in st.session_state:
    st.session_state.alert = False
if "alert_shown" not in st.session_state:
    st.session_state.alert_shown = False
if "app_started" not in st.session_state:
    st.session_state.app_started = False

# ---------------- SPLASH SCREEN ----------------
if not st.session_state.app_started:
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.image("logo.png", width=200)
        st.title("Smart Tourist Safety System")

    time.sleep(2)
    st.session_state.app_started = True
    st.rerun()

# ---------------- LOGIN ----------------
def login():
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.image("logo.png", width=150)
        st.title("Login")

        name = st.text_input("Name")
        email = st.text_input("Email")

        if st.button("Login"):
            if name and email:
                st.session_state.logged_in = True
                st.session_state.page = "dashboard"
                st.rerun()
            else:
                st.error("Enter all details")

# ---------------- NAVBAR ----------------
def navbar():
    col1, col2, col3 = st.columns(3)

    if col1.button("📍 Live Map"):
        st.session_state.page = "map"
        st.rerun()

    if col2.button("🚨 SOS"):
        st.session_state.page = "sos"
        st.rerun()

    if col3.button("🏥 Nearby"):
        st.session_state.page = "nearby"
        st.rerun()

# ---------------- BACK BUTTON ----------------
def back_button():
    if st.button("⬅️ Back to Dashboard"):
        st.session_state.page = "dashboard"
        st.rerun()

# ---------------- DASHBOARD ----------------
def dashboard():
    st.title("📊 Dashboard")

    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.page = "login"
        st.rerun()

    navbar()
    st.write("Select a module to continue.")

# ---------------- GEO-FENCING ----------------
def check_zone(lat, lon):
    zones = [
        {"name": "Forest Restricted Area", "lat": 17.45, "lon": 78.45, "radius": 0.03},
        {"name": "Cliff Danger Zone", "lat": 17.50, "lon": 78.40, "radius": 0.02},
        {"name": "Military Restricted Area", "lat": 17.42, "lon": 78.48, "radius": 0.025}
    ]

    for z in zones:
        dist = np.sqrt((lat - z["lat"])**2 + (lon - z["lon"])**2)
        if dist < z["radius"]:
            return False, z["name"]

    return True, "Safe Area"

# ---------------- AI DETECTION ----------------
def detect_abnormal(speed, lat, lon):
    abnormal = False

    if "speed_history" not in st.session_state:
        st.session_state.speed_history = []
    if "location_history" not in st.session_state:
        st.session_state.location_history = []

    st.session_state.speed_history.append(speed)
    st.session_state.location_history.append((lat, lon))

    st.session_state.speed_history = st.session_state.speed_history[-10:]
    st.session_state.location_history = st.session_state.location_history[-10:]

    if speed > 15:
        abnormal = True

    if len(st.session_state.speed_history) > 2:
        if abs(speed - st.session_state.speed_history[-2]) > 10:
            abnormal = True

    if speed < 1:
        st.session_state.idle_time += 1
    else:
        st.session_state.idle_time = 0

    if st.session_state.idle_time > 5:
        abnormal = True

    if len(st.session_state.speed_history) >= 5:
        if np.mean(st.session_state.speed_history) < 2:
            abnormal = True

    if len(st.session_state.speed_history) > 2:
        if st.session_state.speed_history[-2] > 10 and speed < 1:
            abnormal = True

    if len(st.session_state.location_history) >= 3:
        x1,y1 = st.session_state.location_history[-3]
        x2,y2 = st.session_state.location_history[-2]
        x3,y3 = st.session_state.location_history[-1]

        dx1,dy1 = x2-x1, y2-y1
        dx2,dy2 = x3-x2, y3-y2

        if dx1*dx2 + dy1*dy2 < 0:
            abnormal = True

    return abnormal

# ---------------- LIVE MAP ----------------
def live_map():
    st.title("📍 Live Tracking")

    back_button()
    navbar()

    c1, c2 = st.columns(2)

    if c1.button("▶️ Start Tracking"):
        st.session_state.tracking = True

    if c2.button("⏹️ Stop Tracking"):
        st.session_state.tracking = False

    if st.session_state.tracking:
        lat = np.random.uniform(17.3, 17.6)
        lon = np.random.uniform(78.3, 78.6)

        st.map(pd.DataFrame({"lat":[lat],"lon":[lon]}))
        st.write(f"📍 Location: {lat:.4f}, {lon:.4f}")

        is_safe, zone = check_zone(lat, lon)

        if not is_safe:
            st.error(f"⚠️ RESTRICTED AREA: {zone}")
        else:
            st.success("✅ SAFE ZONE")

        speed = np.random.uniform(0,20)
        st.write(f"🚶 Speed: {speed:.2f} km/h")

        abnormal = detect_abnormal(speed, lat, lon)

        if (abnormal or not is_safe) and not st.session_state.alert_shown:
            st.session_state.alert = True
            st.session_state.alert_shown = True

        if st.session_state.alert:
            st.warning("⚠️ Abnormal activity detected! Are you safe?")

            a,b = st.columns(2)

            if a.button("Yes (Safe)"):
                st.session_state.alert = False
                st.session_state.alert_shown = False

            if b.button("SOS"):
                trigger_sos(lat, lon)
                st.session_state.alert = False
                st.session_state.alert_shown = False

        time.sleep(1)
        st.rerun()

# ---------------- SOS ----------------
def sos():
    st.title("🚨 Emergency SOS")

    back_button()
    navbar()

    if st.button("Send SOS"):
        lat = np.random.uniform(17.3,17.6)
        lon = np.random.uniform(78.3,78.6)
        trigger_sos(lat, lon)

def trigger_sos(lat, lon):
    st.error("🚨 SOS ALERT SENT!")
    st.write(f"📍 Location: {lat:.4f}, {lon:.4f}")
    st.write("Emergency contacts notified!")

# ---------------- NEARBY ----------------
def nearby():
    st.title("🏥 Nearby Services")

    back_button()
    navbar()

    df = pd.DataFrame({
        "Name":["Hospital A","Police Station","Hotel X","Restaurant Y"],
        "Type":["Hospital","Police","Hotel","Restaurant"],
        "lat":[17.44,17.46,17.43,17.45],
        "lon":[78.44,78.46,78.43,78.45]
    })

    opt = st.selectbox("Select Service", df["Type"].unique())
    res = df[df["Type"]==opt]

    st.write(res)
    st.map(res)

# ---------------- MAIN ----------------
if not st.session_state.logged_in:
    login()
else:
    if st.session_state.page == "dashboard":
        dashboard()
    elif st.session_state.page == "map":
        live_map()
    elif st.session_state.page == "sos":
        sos()
    elif st.session_state.page == "nearby":
        nearby()