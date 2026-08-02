import streamlit as st
import requests

st.set_page_config(page_title="GreenGuide AI", layout="centered")

st.header("🌱 GreenGuide AI")
st.caption("AI-powered Crop Disease Diagnosis & Advisory")
# =========================
# SIDEBAR HISTORY
# =========================

st.sidebar.title("📜 History")

try:
    BACKEND_URL = "http://127.0.0.1:8000"

    history_response = requests.get(
        f"{BACKEND_URL}/history",
        timeout=30
    )

    history_data = (
        history_response.json()
        if history_response.status_code == 200
        else []
    )

    if len(history_data) == 0:
        st.sidebar.info("No history found")
    else:
        for item in reversed(history_data):
            st.sidebar.markdown("---")
            if st.sidebar.button(f"🦠 {item['disease']}", key=item["id"]):
                st.session_state["selected_history"] = item

            st.sidebar.write(f"📍 {item['city']}")
            st.sidebar.write(f"🕒 {item['created_at']}")

except Exception as e:
    st.sidebar.error(f"History not loading: {e}")

# =========================
# SHOW SELECTED HISTORY
# =========================

if "selected_history" in st.session_state:
    item = st.session_state["selected_history"]
    analysis = item["analysis"]

    st.markdown("---")
    st.header("📜 Previous Analysis")

    st.subheader("🦠 Disease")
    st.error(item["disease"])

    st.subheader("📊 Confidence")
    st.success(item["confidence"])

    st.subheader("⚠ Symptoms")
    for symptom in analysis.get("symptoms", []):
        st.write(f"• {symptom}")

    st.subheader("💊 Treatment")
    for treatment in analysis.get("treatment", []):
        st.write(f"✅ {treatment}")

    st.subheader("🛡 Prevention")
    for prevention in analysis.get("prevention", []):
        st.write(f"🌱 {prevention}")

    st.markdown("---")

# FIX: Clear the session state when history is deleted to prevent "Ghost" data showing
if st.sidebar.button("🗑 Clear History"):
    requests.delete(f"{BACKEND_URL}/history")
    
    if "selected_history" in st.session_state:
        del st.session_state["selected_history"]
        
    st.toast("History cleared successfully!", icon="🗑️")
    st.rerun()

# =========================
# NEW ANALYSIS SECTION
# =========================

# Upload image
uploaded_file = st.file_uploader(
    "📸 Upload crop image (Optional)",
    type=["jpg", "jpeg", "png"]
)

# User query
query = st.text_input("Enter crop problem:")
city = st.text_input("📍 Enter Your City", "Kanpur")

# Analyze button
if st.button("🔍 Analyze"):
    if query:
        with st.spinner("AI is analyzing your crop... 🌱"):
            files = {}
            if uploaded_file:
                files["image"] = (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )

            data = {
                "query": query,
                "city": city
            }

            try:
                response = requests.post(
                    f"{BACKEND_URL}/analyze",
                    data=data,
                    files=files,
                    timeout=120
                )
            except Exception as e:
                st.error(f"Backend connection failed: {e}")
                st.stop()

            # Safe JSON handling
            try:
                result_json = response.json()
                
                # FIX: Check if the backend sent a failure status!
                if result_json.get("status") == "failed":
                    st.error(f"🚨 Backend Error: {result_json.get('error')}")
                    st.stop()
                    
            except Exception as e:
                st.error(f"Error parsing backend response: {e}")
                st.text(response.text)
                st.stop()

        st.success("Analysis Complete ✅")

        # Show uploaded image
        if uploaded_file:
            st.image(
                uploaded_file,
                caption="Uploaded Image",
                use_container_width=True
            )

        st.markdown("---")
        st.header("🌿 AI Recommendation")

        analysis = result_json.get("result", {}).get("analysis", {})
        weather = result_json.get("result", {}).get("weather_data", {})

        # Display Weather Data gracefully
        if weather:
            st.subheader("🌦 Current Weather")
            col1, col2, col3 = st.columns(3)
            col1.metric("Temperature", f"{weather.get('temperature', 'N/A')} °C")
            col2.metric("Humidity", f"{weather.get('humidity', 'N/A')}%")
            col3.metric("Wind", f"{weather.get('wind_speed', 'N/A')} m/s")

        # If AI failed to return proper JSON
        if "raw_response" in analysis:
            st.subheader("🌿 AI Response")
            st.write(analysis["raw_response"])
        else:
            # Disease
            st.subheader("🦠 Disease")
            st.error(analysis.get("disease", "Unknown"))

            # Confidence
            st.subheader("📊 Confidence")
            st.success(analysis.get("confidence", "N/A"))

            # Symptoms
            st.subheader("⚠ Symptoms")
            for symptom in analysis.get("symptoms", []):
                st.write(f"• {symptom}")

            # Treatment
            st.subheader("💊 Treatment")
            for treatment in analysis.get("treatment", []):
                st.write(f"✅ {treatment}")

            # Prevention
            st.subheader("🛡 Prevention")
            for prevention in analysis.get("prevention", []):
                st.write(f"🌱 {prevention}")

    else:
        st.warning("Please enter a crop problem before analyzing.")