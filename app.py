# ------------------------------------------------------------
# Crop Disease Early Warning - simple Streamlit version
# The farmer types in the weather. No weather API, no images.
# ------------------------------------------------------------
import streamlit as st

# ---------- PART 1: DISEASE DATA ----------
DISEASES = {
    "Tomato - Early Blight": {
        "temp_range": (24, 29),
        "min_humidity": 80,
        "min_rain": 10,
        "min_wetness": 6,
        "impact": "Dark spots with rings appear on older leaves first. "
                  "Leaves dry up and fall, so fruits get sunburnt and smaller.",
        "advice": "Remove infected lower leaves, avoid watering from above, "
                  "and keep space between plants for airflow.",
    },
    "Tomato - Late Blight": {
        "temp_range": (10, 24),
        "min_humidity": 90,
        "min_rain": 10,
        "min_wetness": 10,
        "impact": "Spreads very fast in cool, wet weather. Leaves and fruits "
                  "turn brown-black and rot, and a whole field can be lost in days.",
        "advice": "Inspect the field daily, remove infected plants early, "
                  "and contact a local expert quickly.",
    },
    "Potato - Late Blight": {
        "temp_range": (10, 24),
        "min_humidity": 90,
        "min_rain": 10,
        "min_wetness": 10,
        "impact": "Leaves turn black and die back, and tubers can rot in the "
                  "soil or in storage. This is the most damaging potato disease.",
        "advice": "Check leaves often, do not store tubers from infected "
                  "plants, and ask an expert about protective measures.",
    },
    "Wheat - Yellow Rust": {
        "temp_range": (8, 16),
        "min_humidity": 80,
        "min_rain": 5,
        "min_wetness": 6,
        "impact": "Yellow stripes appear on leaves. The plant makes less food, "
                  "so grains become fewer and lighter.",
        "advice": "Walk the field and check leaves for yellow stripes. "
                  "Report early to a local agriculture expert.",
    },
    "Wheat - Powdery Mildew": {
        "temp_range": (15, 22),
        "min_humidity": 70,
        "min_rain": 0,
        "min_wetness": 4,
        "impact": "White powdery patches cover leaves and stems. Leaves "
                  "weaken and grain filling is reduced.",
        "advice": "Avoid too much nitrogen fertiliser, keep the crop "
                  "airy, and watch for white patches.",
    },
}

# ---------- PART 2: RISK CALCULATION ----------
def calculate_risk(disease, temp, humidity, rain, wetness, had_before):
    score = 0
    reasons = []

    low, high = disease["temp_range"]
    if low <= temp <= high:
        score += 25
        reasons.append((f"Temperature {temp} C is in the risky range {low}-{high} C", True))
    else:
        reasons.append((f"Temperature {temp} C is outside the risky range {low}-{high} C", False))

    if humidity >= disease["min_humidity"]:
        score += 25
        reasons.append((f"Humidity {humidity}% is high enough (needs {disease['min_humidity']}%+)", True))
    else:
        reasons.append((f"Humidity {humidity}% is below {disease['min_humidity']}%", False))

    if rain >= disease["min_rain"]:
        score += 20
        reasons.append((f"Rainfall {rain} mm is enough to help spread", True))
    else:
        reasons.append((f"Rainfall {rain} mm is below {disease['min_rain']} mm", False))

    if wetness >= disease["min_wetness"]:
        score += 20
        reasons.append((f"Leaves stay wet {wetness} hrs/day (needs {disease['min_wetness']}+)", True))
    else:
        reasons.append((f"Leaves stay wet {wetness} hrs/day, below {disease['min_wetness']}", False))

    if had_before:
        score += 10
        reasons.append(("This disease was seen in your field before", True))
    else:
        reasons.append(("No past history of this disease", False))

    return score, reasons


def get_level(score):
    if score >= 75:
        return "Severe", 30, 60
    elif score >= 50:
        return "High", 15, 30
    elif score >= 25:
        return "Moderate", 5, 15
    else:
        return "Low", 0, 5

# ---------- PART 3: THE SCREEN ----------
st.set_page_config(page_title="Crop Disease Early Warning", page_icon="🌾")
st.title("🌾 Crop Disease Early Warning")
st.write("Choose a disease, enter your field's weather, and get a risk report.")

with st.form("assessment_form"):
    st.subheader("Step 1: Choose a disease")
    disease_name = st.selectbox("Which disease do you want to check?", list(DISEASES.keys()))

    st.subheader("Step 2: Enter your field's weather")
    temp = st.number_input("Average temperature (°C)", min_value=-5.0, max_value=50.0, value=25.0)
    humidity = st.slider("Average humidity (%)", 0, 100, 70)
    rain = st.number_input("Rainfall in the last 7 days (mm)", min_value=0.0, max_value=500.0, value=0.0)
    wetness = st.slider("Hours per day leaves stay wet", 0, 24, 6)

    st.subheader("Step 3: Field details")
    area = st.number_input("Field size (acres)", min_value=0.1, value=1.0)
    had_before = st.checkbox("This disease has appeared in my field before")

    submitted = st.form_submit_button("Check my risk")

# ---------- PART 4: THE REPORT ----------
if submitted:
    disease = DISEASES[disease_name]
    score, reasons = calculate_risk(disease, temp, humidity, rain, wetness, had_before)
    level, loss_low, loss_high = get_level(score)

    st.divider()
    st.header(f"Report: {disease_name}")

    st.metric("Risk score", f"{score} / 100")
    st.progress(score / 100)

    if level == "Low":
        st.success(f"Risk level: {level}")
    elif level == "Moderate":
        st.info(f"Risk level: {level}")
    elif level == "High":
        st.warning(f"Risk level: {level}")
    else:
        st.error(f"Risk level: {level}")

    st.subheader("Why this score?")
    for text, ok in reasons:
        st.write(("✅ " if ok else "❌ ") + text)

    st.subheader("Possible impact on your field")
    st.write(disease["impact"])
    acres_low = round(area * loss_low / 100, 2)
    acres_high = round(area * loss_high / 100, 2)
    st.write(
        f"If the disease spreads, roughly **{loss_low}-{loss_high}%** of your harvest "
        f"could be affected, about **{acres_low}-{acres_high} acres'** worth of "
        f"your {area} acres."
    )

    st.subheader("What you can do")
    st.write(disease["advice"])
    st.caption("This is a simple guide, not a replacement for a local agriculture "
               "expert. Please consult one before applying any chemicals.")
