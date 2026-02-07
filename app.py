from dotenv import load_dotenv
import os
load_dotenv()

import streamlit as st
from tavily import TavilyClient

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_TRIGGER_THRESHOLD = 0.5

st.set_page_config(page_title="Threatly", page_icon="", layout="centered")

if not TAVILY_API_KEY:
    st.error("Tavily API key not found. Check your .env file.")
    st.stop()

tavily = TavilyClient(api_key=TAVILY_API_KEY)


AUTHORITY_QUERIES = {
    "Violence / Incitement": "police advisory incitement violence warning",
    "Medical Misinformation": "WHO official warning fake medical cure",
    "Hate Speech / Targeting": "government advisory hate speech violence",
    "Scam / Financial Fraud": "RBI official warning financial scam",
    "Panic / Fear-Inducing Misinformation": "government advisory false rumours panic",
    "Potential Video Misinformation": "government advisory fake viral video"
}


AUTHORITY_LABELS = {
    "Violence / Incitement": "Law enforcement agencies",
    "Medical Misinformation": "World Health Organization (WHO)",
    "Hate Speech / Targeting": "Government authorities",
    "Scam / Financial Fraud": "Reserve Bank of India (RBI)",
    "Panic / Fear-Inducing Misinformation": "Government advisory bodies",
    "Potential Video Misinformation": "Government fact-check units"
}


st.title(" Threatly – Harm Risk Analyzer")
st.write("Understand the **real-world harm** behind viral text or video content.")

mode = st.radio("Choose input type:", ["Text", "Video"])

text = ""
video = None

if mode == "Text":
    text = st.text_area(" Paste viral content here", height=150)
else:
    video = st.file_uploader(" Upload a video", type=["mp4", "mov", "avi"])
    if video:
        st.video(video)


def fetch_official_warning(harm_type):
    query = AUTHORITY_QUERIES.get(harm_type)
    if not query:
        return None

    response = tavily.search(
        query=query,
        search_depth="basic",
        max_results=1
    )

    results = response.get("results", [])
    return results[0] if results else None


if st.button(" Analyze Harm Risk"):

    if mode == "Text" and text.strip() == "":
        st.warning("Please paste some text.")
        st.stop()

    if mode == "Video" and video is None:
        st.warning("Please upload a video.")
        st.stop()

    risk = 0.0
    harm_present = False
    harm_type = "None"
    explanation = []
    action = "No action needed."

    t = text.lower() if mode == "Text" else ""

    if any(w in t for w in ["kill", "attack", "burn", "riot"]):
        risk = 0.8
        harm_type = "Violence / Incitement"
        harm_present = True
        action = "Do not share. Report immediately."
        explanation = ["Contains violent or inciting language."]

    elif any(w in t for w in ["stop medicines", "vaccine is fake", "doctors are lying"]):
        risk = 0.7
        harm_type = "Medical Misinformation"
        harm_present = True
        action = "Do not follow this advice."
        explanation = ["Encourages harmful medical behavior."]

    elif any(w in t for w in ["those people", "they are evil", "hate them"]):
        risk = 0.6
        harm_type = "Hate Speech / Targeting"
        harm_present = True
        action = "Avoid sharing. Report hate content."
        explanation = ["Targets a group with hostility."]

    elif any(w in t for w in ["send otp", "click this link", "account blocked", "pay now"]):
        risk = 0.75
        harm_type = "Scam / Financial Fraud"
        harm_present = True
        action = "Never share personal details."
        explanation = ["Attempts to extract sensitive information."]

    elif any(w in t for w in ["emergency", "share immediately", "before deleted"]):
        risk = 0.45
        harm_type = "Panic / Fear-Inducing Misinformation"
        harm_present = True
        action = "Verify before sharing."
        explanation = ["Creates unnecessary fear and urgency."]

    elif mode == "Video":
        risk = 0.5
        harm_type = "Potential Video Misinformation"
        harm_present = True
        action = "Verify source before sharing."
        explanation = ["Video may be misleading or out of context."]

    
    st.subheader(" Harm Assessment Report")

    st.metric("Risk Score", f"{risk*100:.2f}%")
    st.metric("Type of Harm", harm_type)

    st.progress(int(risk * 100))
    st.info(action)

    st.markdown("###  Explanation")
    for e in explanation:
        st.write(f"• {e}")

    
    if risk >= TAVILY_TRIGGER_THRESHOLD:
        st.divider()
        st.subheader(" Official Warning")

        authority = AUTHORITY_LABELS.get(harm_type, "Official authorities")

        with st.spinner("Checking official warnings..."):
            source = fetch_official_warning(harm_type)

        st.warning(f" {authority} have issued warnings about similar content.")

        if source:
            st.caption("Source:")
            st.markdown(f"[Read official advisory]({source['url']})")
        else:
            st.info("No official advisory found, but similar harm patterns exist.")

    st.caption("Threatly prototype – designed to help users pause before harm happens.")
