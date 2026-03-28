import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier

# ================= SESSION STATE =================
if "show_analysis" not in st.session_state:
    st.session_state.show_analysis = False

if "show_ai" not in st.session_state:
    st.session_state.show_ai = False

# ================= PAGE CONFIG =================
st.set_page_config(page_title="Drilling Analyzer", layout="wide")

# ================= UI STYLE =================
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stMetric {
        background-color: #262730;
        padding: 10px;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# ================= HEADER =================
st.title("🛢️ Drilling Pressure & Safety Analyzer")
st.markdown("#### AI + Physics Based Decision Tool")
st.info("Analyze wellbore pressure conditions and prevent Kick & Fracture risks in real-time.")

st.divider()

# ================= INPUT =================
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("📥 Mud Data")
    mud_weight = st.number_input("Mud Weight (ppg)", min_value=0.0)

with col2:
    st.subheader("📏 Depth Data")
    depth = st.number_input("Depth (ft)", min_value=0.0)

with col3:
    st.subheader("🧪 Pressure Data")
    formation_pressure = st.number_input("Formation Pressure (psi)", min_value=0.0)
    fracture_pressure = st.number_input("Fracture Pressure (psi)", min_value=0.0)

st.divider()

# ================= BUTTONS =================
colA, colB, colC = st.columns(3)

with colA:
    if st.button("🧮 Analyze (Physics)"):
        st.session_state.show_analysis = True

with colB:
    if st.button("🤖 Predict (AI)"):
        st.session_state.show_ai = True

with colC:
    if st.button("🔄 Reset"):
        st.session_state.show_analysis = False
        st.session_state.show_ai = False

# ================= CALCULATION =================
if st.session_state.show_analysis:

    st.subheader("🧮 Physics-Based Result")

    if depth == 0:
        st.error("❌ Depth cannot be zero")

    else:
        hydrostatic = 0.052 * mud_weight * depth

        st.metric("Hydrostatic Pressure", f"{hydrostatic:.2f} psi")

        if formation_pressure >= fracture_pressure:
            st.error("❌ Formation pressure must be less than fracture pressure")

        else:
            if hydrostatic < formation_pressure:
                st.error("🚨 Kick Risk (Underbalanced)")
            elif hydrostatic > fracture_pressure:
                st.warning("⚠️ Fracture Risk (Overbalanced)")
            else:
                st.success("✅ Safe Drilling Window")

        min_mw = formation_pressure / (0.052 * depth)
        max_mw = fracture_pressure / (0.052 * depth)

        st.info(f"🎯 Safe Mud Weight Range: {min_mw:.2f} – {max_mw:.2f} ppg")

# ================= GRAPH =================
st.divider()
st.subheader("📊 Pressure vs Depth Graph")

if depth > 0:

    depth_values = np.linspace(0, depth, 50)

    hydro_curve = 0.052 * mud_weight * depth_values
    formation_curve = [formation_pressure] * len(depth_values)
    fracture_curve = [fracture_pressure] * len(depth_values)

    plt.figure(figsize=(8,5))
    plt.plot(depth_values, hydro_curve, linewidth=3, label="Hydrostatic")
    plt.plot(depth_values, formation_curve, linestyle='--', label="Formation")
    plt.plot(depth_values, fracture_curve, linestyle='--', label="Fracture")

    plt.xlabel("Depth (ft)")
    plt.ylabel("Pressure (psi)")
    plt.title("Pressure Profile")
    plt.legend()

    st.pyplot(plt)

# ================= AI MODEL =================
X = []
y = []

for mw in range(8, 15):
    for d in range(3000, 8000, 1000):

        hydro = 0.052 * mw * d
        formation = hydro + np.random.randint(-500, 500)
        fracture = formation + np.random.randint(300, 800)

        if hydro < formation:
            label = 0
        elif hydro > fracture:
            label = 2
        else:
            label = 1

        X.append([mw, d, formation, fracture, hydro])
        y.append(label)

model = RandomForestClassifier(n_estimators=100)
model.fit(X, y)

# ================= AI RESULT =================
if st.session_state.show_ai:

    st.subheader("🤖 AI Prediction")

    if depth == 0:
        st.error("❌ Depth cannot be zero")

    else:
        hydro_input = 0.052 * mud_weight * depth

        pred = model.predict([[mud_weight, depth, formation_pressure, fracture_pressure, hydro_input]])

        if pred[0] == 0:
            st.error("🤖 AI Prediction: Kick Risk")
        elif pred[0] == 1:
            st.success("🤖 AI Prediction: Safe")
        else:
            st.warning("🤖 AI Prediction: Fracture Risk")