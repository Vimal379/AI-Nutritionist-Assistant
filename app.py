import streamlit as st
import requests
import time
from typing import Dict, Optional

# --- Constants ---
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"
GEMINI_API_KEY =  "# Set your API key here (replace with actual key)"

# --- Page Configuration ---
def configure_page():
    st.set_page_config(
        page_title="AI Nutritionist Assistant",
        page_icon="🍏",
        layout="centered",
        initial_sidebar_state="collapsed"
    )

# --- Custom CSS ---
def inject_custom_css():
    st.markdown("""
    <style>
        .stTextInput input, .stNumberInput input, .stSelectbox select {
            border-radius: 8px !important;
            padding: 10px !important;
        }
        .stButton button {
            width: 100%;
            border-radius: 8px;
            padding: 10px;
            background-color: #4CAF50;
            color: white;
            font-weight: bold;
            transition: all 0.3s;
        }
        .stButton button:hover {
            background-color: #45a049;
            transform: scale(1.01);
        }
        .title {
            color: #4CAF50;
            text-align: center;
            margin-bottom: 0.5rem;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 2rem;
        }
        .response-box {
            background-color: black;
            border-radius: 10px;
            padding: 20px;
            margin-top: 20px;
            border-left: 5px solid #4CAF50;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .spinner-container {
            display: flex;
            justify-content: center;
            margin: 2rem 0;
        }
        .error-message {
            color: #ff4444;
            background-color: #ffebee;
            padding: 1rem;
            border-radius: 8px;
            margin: 1rem 0;
        }
    </style>
    """, unsafe_allow_html=True)

# --- Session State Management ---
def initialize_session_state():
    if 'questions_asked' not in st.session_state:
        st.session_state.questions_asked = False
    if 'user_responses' not in st.session_state:
        st.session_state.user_responses = {}
    if 'diet_plan' not in st.session_state:
        st.session_state.diet_plan = None

# --- API Functions ---
def generate_diet_plan(responses: Dict) -> Optional[str]:
    """Generate diet plan using Gemini API"""
    if not GEMINI_API_KEY:
        st.error("API key is not configured. Please contact the administrator.")
        return None

    prompt = f"""
    Create a detailed personalized diet plan based on the following information:

    Personal Details:
    - Age: {responses['age']}
    - Gender: {responses['gender']}
    - Height: {responses['height']} cm
    - Current Weight: {responses['weight']} kg

    Goals & Preferences:
    - Goal: {responses['goal']}
    - Dietary Preference: {responses['diet_preference']}
    - Activity Level: {responses['activity_level']}
    - Appetite Level: {responses['appetite_level']}

    Health Considerations:
    - Health Conditions: {responses['health_conditions'] or 'None reported'}

    Please provide:
    1. A comprehensive 7-day meal plan with breakfast, lunch, dinner, and snacks
    2. Suggested portion sizes and nutritional information
    3. General dietary advice tailored to this profile
    4. Specific recommendations based on the user's goals and health conditions
    5. Tips for meal preparation and timing
    """

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY
    }

    body = {
        "contents": [{
            "role": "user",
            "parts": [{"text": prompt}]
        }]
    }

    try:
        response = requests.post(GEMINI_API_URL, headers=headers, json=body, timeout=30)
        response.raise_for_status()
        result = response.json()
        return result['candidates'][0]['content']['parts'][0]['text']
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed: {str(e)}")
        return None
    except (KeyError, ValueError) as e:
        st.error(f"Error parsing API response: {str(e)}")
        return None

# --- Form Components ---
def display_user_form():
    """Display the user input form"""
    with st.form("user_info_form"):
        st.subheader("Tell us about yourself", divider="green")
        
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", min_value=1, max_value=120, step=1, help="Enter your age in years")
            gender = st.selectbox("Gender", ["Male", "Female", "Other", "Prefer not to say"])
            height = st.number_input("Height (cm)", min_value=100, max_value=250, step=1, help="Enter your height in centimeters")
        
        with col2:
            weight = st.number_input("Current Weight (kg)", min_value=30, max_value=300, step=1, help="Enter your current weight in kilograms")
            goal = st.selectbox("Goal", [
                "Weight loss", 
                "Weight gain", 
                "Muscle gain", 
                "Fat loss", 
                "Maintain weight",
                "Improve overall health"
            ])
            diet_preference = st.selectbox("Dietary Preference", [
                "Vegetarian", 
                "Non-vegetarian", 
                "Vegan", 
                "Eggetarian", 
                "Pescatarian",
                "Flexitarian"
            ])
        
        activity_level = st.selectbox("Activity Level", [
            "Sedentary (little or no exercise)",
            "Lightly active (light exercise/sports 1-3 days/week)",
            "Moderately active (moderate exercise/sports 3-5 days/week)",
            "Very active (hard exercise/sports 6-7 days/week)",
            "Extra active (very hard exercise/sports & physical job)"
        ], help="Select the option that best describes your activity level")
        
        health_conditions = st.text_input(
            "Health Conditions (if any)", 
            placeholder="Diabetes, hypertension, etc.",
            help="List any medical conditions that might affect your diet"
        )
        
        appetite_level = st.selectbox("Appetite Level", [
            "Poor (struggle to eat enough)",
            "Normal (regular hunger cues)",
            "High (frequently hungry)"
        ], help="How would you describe your typical appetite?")
        
        submitted = st.form_submit_button("Generate Diet Plan", type="primary")
        
        if submitted:
            st.session_state.user_responses = {
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight,
                "goal": goal,
                "diet_preference": diet_preference,
                "activity_level": activity_level,
                "health_conditions": health_conditions,
                "appetite_level": appetite_level
            }
            return True
    return False

# --- Results Display ---
def display_results():
    """Display the generated diet plan"""
    st.markdown("<h2 style='text-align: center;'>Your Personalized Diet Plan</h2>", unsafe_allow_html=True)
    st.markdown(f"<div class='response-box'>{st.session_state.diet_plan}</div>", unsafe_allow_html=True)
    
    if st.button("Start Over", type="primary"):
        st.session_state.questions_asked = False
        st.session_state.user_responses = {}
        st.session_state.diet_plan = None
        st.rerun()

# --- Main App Logic ---
def main():
    configure_page()
    inject_custom_css()
    initialize_session_state()
    
    st.markdown("<h1 class='title'>🍏 AI Nutritionist Assistant</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Get personalized diet recommendations based on your goals and preferences</p>", unsafe_allow_html=True)
    
    if not st.session_state.questions_asked:
        if display_user_form():
            st.session_state.questions_asked = True
            with st.spinner("Generating your personalized diet plan... This may take a moment."):
                st.session_state.diet_plan = generate_diet_plan(st.session_state.user_responses)
            if st.session_state.diet_plan:
                st.rerun()
    
    if st.session_state.diet_plan:
        display_results()

if __name__ == "__main__":
    main()