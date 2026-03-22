import streamlit as st
import google.generativeai as genai
import json
import os
import re
from datetime import datetime

# --- Page Config ---
st.set_page_config(
    page_title="Janm Kundali Generator", 
    page_icon="🕉️", 
    layout="centered", 
    initial_sidebar_state="collapsed"
)

# --- Configuration ---
# Hardcoded API Key and Model
USER_API_KEY = "AIzaSyBRTcglKnqoR9guWPIgXc5K7quAR1M-FRU"
genai.configure(api_key=USER_API_KEY)

@st.cache_resource
def get_best_model():
    try:
        available_models = [m.name.replace("models/", "") for m in genai.list_models() if "generateContent" in m.supported_generation_methods]
        
        # Priority mapping: searches for the absolute lowest cost model endpoint
        priority_models = [
            "gemini-2.5-flash-lite",
            "gemini-2.0-flash-lite",
            "gemini-flash-lite-latest",
            "gemini-1.5-flash-8b",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-flash"
        ]
        
        for pref in priority_models:
            for actual_model in available_models:
                if pref in actual_model:
                    return actual_model
                    
        return available_models[0] if available_models else "gemini-1.5-pro"
    except Exception:
        return "gemini-1.5-pro"

MODEL_NAME = get_best_model()

# --- Advanced CSS for Premium Look ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@300;400;600&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #FFFDF9 0%, #FFF3E0 100%);
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Cinzel', serif;
        color: #8B0000;
        text-align: center;
    }
    
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 0px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .subtitle {
        text-align: center;
        color: #B8860B;
        font-size: 1.1rem;
        margin-bottom: 40px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 2px;
    }

    .stForm {
        background-color: rgba(255, 255, 255, 0.95);
        border: 2px solid #DAA520;
        border-radius: 12px;
        padding: 30px;
        box-shadow: 0px 8px 30px rgba(218, 165, 32, 0.15);
    }
    
    .stButton>button {
        background: linear-gradient(90deg, #8B0000 0%, #B22222 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-family: 'Cinzel', serif;
        font-weight: bold;
        font-size: 1.2rem;
        box-shadow: 0px 4px 12px rgba(139, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0px 6px 16px rgba(139, 0, 0, 0.4);
        color: #FFD700;
        border: none;
    }
    
    /* Input field styling */
    .stTextInput>div>div>input, .stDateInput>div>div>input, .stTimeInput>div>div>input {
        border-bottom: 2px solid #DAA520 !important;
        background-color: transparent;
        border-radius: 0px;
        border-top: none;
        border-left: none;
        border-right: none;
        font-family: 'Inter', sans-serif;
    }
    
    .stTextInput>div>div>input:focus, .stDateInput>div>div>input:focus, .stTimeInput>div>div>input:focus {
        box-shadow: none;
        border-bottom: 2px solid #8B0000 !important;
    }

    .kundali-container {
        display: flex;
        justify-content: center;
        margin: 40px 0;
        position: relative;
    }
    
    .kundali-chart {
        max-width: 550px;
        width: 100%;
        background-color: #FEF8E7;
        border: 4px solid #8B0000;
        box-shadow: 0px 10px 30px rgba(0, 0, 0, 0.2);
    }
    
    .card-insight {
        background-color: rgba(255, 255, 255, 0.95);
        padding: 30px;
        border-radius: 12px;
        border-left: 6px solid #DAA520;
        margin-bottom: 25px;
        box-shadow: 0px 8px 25px rgba(0, 0, 0, 0.08);
        line-height: 1.8;
    }
    
    .card-insight p {
        font-family: 'Inter', sans-serif;
        color: #333;
        font-size: 1.05rem;
        white-space: pre-wrap;
    }

    .stRadio label {
        font-weight: 600;
        color: #8B0000;
        font-family: 'Cinzel', serif;
    }
</style>
""", unsafe_allow_html=True)

def parse_llm_json(response_text):
    try:
        return json.loads(response_text)
    except:
        match = re.search(r"\{.*\}", response_text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
    return None

def generate_svg_chart(houses_data):
    positions = {
        "1": (200, 100), "2": (100, 33), "3": (33, 100), "4": (100, 200),
        "5": (33, 300), "6": (100, 366), "7": (200, 300), "8": (300, 366),
        "9": (366, 300), "10": (300, 200), "11": (366, 100), "12": (300, 33)
    }
    
    sign_numbers = {
        "Aries": "1", "Taurus": "2", "Gemini": "3", "Cancer": "4", 
        "Leo": "5", "Virgo": "6", "Libra": "7", "Scorpio": "8", 
        "Sagittarius": "9", "Capricorn": "10", "Aquarius": "11", "Pisces": "12"
    }
    
    svg = f"""<div class="kundali-container">
<svg class="kundali-chart" viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">
<!-- Decorative Outer Border -->
<rect x="5" y="5" width="390" height="390" fill="none" stroke="#DAA520" stroke-width="1.5"/>
<!-- Main Frame -->
<rect x="0" y="0" width="400" height="400" fill="none" stroke="#8B0000" stroke-width="3"/>
<line x1="0" y1="0" x2="400" y2="400" stroke="#8B0000" stroke-width="2"/>
<line x1="400" y1="0" x2="0" y2="400" stroke="#8B0000" stroke-width="2"/>
<polygon points="200,0 400,200 200,400 0,200" fill="none" stroke="#8B0000" stroke-width="2"/>
"""

    for house, data in houses_data.items():
        x, y = positions[str(house)]
        sign = data.get('sign', '')
        planets = data.get('planets', [])
        sign_num = sign_numbers.get(sign, sign)
        
        svg += f"""<text x="{x}" y="{y - 12}" font-family="'Cinzel', serif" font-size="14" font-weight="900" fill="#DAA520" text-anchor="middle">{sign_num}</text>"""
        
        if planets:
            for i, p in enumerate(planets):
                p = p[:2].capitalize() if len(p) > 2 and p.upper() != "RAHU" and p.upper() != "KETU" else p
                svg += f"""<text x="{x}" y="{y + 5 + (i * 14)}" font-family="'Inter', sans-serif" font-size="12" fill="#000000" font-weight="bold" text-anchor="middle">{p}</text>"""

    svg += "</svg></div>"
    return svg

# --- Header ---
st.markdown("<h1 class='main-title'>🕉️ AI Janm Kundali</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Vedic Astrology & Cosmic Insights</p>", unsafe_allow_html=True)

# --- Form Inputs ---
with st.form("kundali_form"):
    col1, col2 = st.columns(2)
    name = col1.text_input("Native's Full Name", placeholder="e.g. Rahul Sharma")
    dob = col1.date_input("Date of Birth", min_value=datetime(1900, 1, 1), max_value=datetime.today())
    time = col2.time_input("Time of Birth")
    location = col2.text_input("City & Country of Birth", placeholder="e.g. New Delhi, India")
    
    st.markdown("<br>", unsafe_allow_html=True)
    lang_col1, lang_col2 = st.columns([1, 2])
    with lang_col1:
        language = st.radio("Interpretation Language", ["English", "Hindi"], horizontal=True)
    
    with lang_col2:
        submitted = st.form_submit_button("Consult the Stars 🌟", use_container_width=True)

if submitted:
    if not name or not location:
        st.error("⚠️ Please fill in all the birth details completely.")
    else:
        with st.spinner(f"Analyzing cosmic alignments across the universe for {name}..."):
            prompt = f"""
            You are an expert Vedic astrologer capable of computing a birth chart. 
            Generate a traditional North Indian style Janm Kundali (Birth Chart) for the following native:
            
            Name: {name}
            DOB: {dob}
            Time: {time}
            Location: {location}
            
            Do an approximate astrological calculation based on the location and date/time. 
            Provide the zodiac signs and planets placed in each of the 12 houses. Use standard planet names (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu).
            
            Return the output EXCLUSIVELY as a JSON format structured exactly as follows:
            {{
              "houses": {{
                "1": {{"sign": "Leo", "planets": ["Sun", "Mercury"]}},
                "2": {{"sign": "Virgo", "planets": []}},
                "3": {{"sign": "Libra", "planets": ["Venus"]}},
                "4": {{"sign": "Scorpio", "planets": []}},
                "5": {{"sign": "Sagittarius", "planets": ["Jupiter"]}},
                "6": {{"sign": "Capricorn", "planets": []}},
                "7": {{"sign": "Aquarius", "planets": ["Saturn"]}},
                "8": {{"sign": "Pisces", "planets": []}},
                "9": {{"sign": "Aries", "planets": ["Mars"]}},
                "10": {{"sign": "Taurus", "planets": ["Rahu"]}},
                "11": {{"sign": "Gemini", "planets": ["Moon"]}},
                "12": {{"sign": "Cancer", "planets": ["Ketu"]}}
              }},
              "description": "Provide a detailed 3-4 paragraph traditional Vedic interpretation of the native's personality evaluating Lagna (Ascendant), Moon sign, and core planetary positions. Return this text exclusively in {language}.",
              "predictions": "Provide a comprehensive analysis of future predictions encompassing career, health, relationships, and identifying any major Yogas or Doshas present in the chart. Return this text exclusively in {language}."
            }}
            Output ONLY valid JSON. Your response will be parsed directly.
            """
            
            try:
                model = genai.GenerativeModel(MODEL_NAME)
                response = model.generate_content(prompt)
                
                kundali_data = parse_llm_json(response.text)
                if kundali_data and "houses" in kundali_data:
                    # Chart section
                    st.markdown("---")
                    st.markdown(f"<h2>Rasi Chakra (Birth Chart) for {name}</h2>", unsafe_allow_html=True)
                    svg_html = generate_svg_chart(kundali_data["houses"])
                    st.markdown(svg_html, unsafe_allow_html=True)
                    
                    # Details section
                    desc = kundali_data.get('description', 'Awaiting insights...')
                    pred = kundali_data.get('predictions', 'Awaiting predictions...')
                    
                    st.markdown(f"<div class='card-insight'><h3>📜 Detailed Astrological Analysis</h3><p>{desc}</p></div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='card-insight'><h3>🔮 Accompanying Predictions & Yogas</h3><p>{pred}</p></div>", unsafe_allow_html=True)
                else:
                    st.error("Failed to extract valid chart data from AI response. Please try generating again.")
            except Exception as e:
                st.error(f"Error communicating with Gemini API: {e}")
