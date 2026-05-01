from dotenv import load_dotenv
import os
load_dotenv()

import streamlit as st
from tavily import TavilyClient
from model import harmsense_analyze

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_TRIGGER_THRESHOLD = 0.5

st.set_page_config(page_title="Threatly", page_icon="🛡️", layout="centered")

if not TAVILY_API_KEY:
    st.error("Tavily API key not found. Check your .env file.")
    st.stop()

tavily = TavilyClient(api_key=TAVILY_API_KEY)


AUTHORITY_QUERIES = {
    "Financial Scam": "RBI official warning financial scam",
    "Health Misinformation": "WHO official warning fake medical cure",
    "Violence / Incitement": "police advisory incitement violence warning",
    "Hate Speech / Targeting": "government advisory hate speech violence",
    "Panic / Fear-Inducing Misinformation": "government advisory false rumours panic",
    "Potential Video Misinformation": "government advisory fake viral video",
    "General Risk": "government advisory misinformation warning",
}

AUTHORITY_LABELS = {
    "Financial Scam": "Reserve Bank of India (RBI)",
    "Health Misinformation": "World Health Organization (WHO)",
    "Violence / Incitement": "Law enforcement agencies",
    "Hate Speech / Targeting": "Government authorities",
    "Panic / Fear-Inducing Misinformation": "Government advisory bodies",
    "Potential Video Misinformation": "Government fact-check units",
    "General Risk": "Official authorities",
}


def fetch_official_warning(harm_type):
    query = AUTHORITY_QUERIES.get(harm_type, "government advisory misinformation warning")
    response = tavily.search(
        query=query,
        search_depth="basic",
        max_results=1
    )
    results = response.get("results", [])
    return results[0] if results else None


st.title("🛡️ Threatly – Harm Risk Analyzer")
st.write("Understand the **real-world harm** behind viral text or video content.")

mode = st.radio("Choose input type:", ["Text", "Video"])

text = ""
video = None

if mode == "Text":
    text = st.text_area("📋 Paste viral content here", height=150)
else:
    video = st.file_uploader("🎥 Upload a video", type=["mp4", "mov", "avi"])
    if video:
        st.video(video)


if st.button("🔍 Analyze Harm Risk"):

    if mode == "Text" and text.strip() == "":
        st.warning("Please paste some text.")
        st.stop()

    if mode == "Video" and video is None:
        st.warning("Please upload a video.")
        st.stop()

    st.subheader("📊 Harm Assessment Report")

    if mode == "Text":
        with st.spinner("Analyzing with AI model..."):
            result = harmsense_analyze(text)

        risk = result["risk_score"]
        harm_type = result["category"]
        signals = result["signals"]
        action = result["action"]

        # Map action string to user-friendly advice
        action_advice = {
            "Escalate": "⚠️ Do not share. Report this content immediately.",
            "Monitor": "🔍 Proceed with caution. Verify before sharing.",
        }.get(action, "ℹ️ No immediate action needed.")

        st.metric("Risk Score", f"{risk * 100:.0f}%")
        st.metric("Type of Harm", harm_type)
        st.progress(int(risk * 100))
        st.info(action_advice)

        if signals:
            st.markdown("### 🚩 Detected Signals")
            for s in signals:
                st.write(f"• {s}")
        else:
            st.markdown("### ✅ No specific harm signals detected")

    else:
        # Video mode — model not yet supported for video
        risk = 0.5
        harm_type = "Potential Video Misinformation"
        st.metric("Risk Score", "50%")
        st.metric("Type of Harm", harm_type)
        st.progress(50)
        st.info("🎥 Video analysis is limited. Verify the source before sharing.")

    # Fetch official warning for high-risk content
    if risk >= TAVILY_TRIGGER_THRESHOLD:
        st.divider()
        st.subheader("🔔 Official Warning")

        authority = AUTHORITY_LABELS.get(harm_type, "Official authorities")

        with st.spinner("Checking official warnings..."):
            source = fetch_official_warning(harm_type)

        st.warning(f"⚠️ {authority} have issued warnings about similar content.")

        if source:
            st.caption("Source:")
            st.markdown(f"[Read official advisory]({source['url']})")
        else:
            st.info("No official advisory found, but similar harm patterns exist.")

    st.caption("Threatly prototype – designed to help users pause before harm happens.")
