import os
from datetime import date
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

# Load local .env file if running locally (never commit .env to GitHub)
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="EchoStep — Cochlear Implant Progress Tracker",
    page_icon="🎧",
    layout="wide",
)

# --- Helper Functions ---
def calculate_age_months(start_date: date, end_date: date = None) -> int:
    """Calculates approximate age in whole months between two dates."""
    if end_date is None:
        end_date = date.today()
    months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
    if end_date.day < start_date.day:
        months -= 1
    return max(0, months)


def format_age(months: int) -> str:
    """Formats months into a readable years/months string."""
    years, rem_months = divmod(months, 12)
    parts = []
    if years > 0:
        parts.append(f"{years} yr{'s' if years != 1 else ''}")
    if rem_months > 0 or not parts:
        parts.append(f"{rem_months} mo{'s' if rem_months != 1 else ''}")
    return ", ".join(parts)


def get_groq_api_key() -> str:
    """Safely fetches the Groq API key from Streamlit secrets, env var, or sidebar input."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")


# --- Sidebar: Settings & API Key ---
with st.sidebar:
    st.title("🎧 EchoStep MVP")
    st.caption("Cochlear Implant Milestone & Home Activity Companion")
    st.divider()

    saved_key = get_groq_api_key()
    api_key_input = st.text_input(
        "Groq API Key",
        value=saved_key,
        type="password",
        help="Add GROQ_API_KEY to Streamlit Secrets or your local .env file so you don't have to paste it each time.",
    )

    model_choice = st.selectbox(
        "AI Model",
        options=["openai/gpt-oss-120b", "openai/gpt-oss-20b"],
        index=0,
        help="gpt-oss-120b gives richer clinical-style explanations; gpt-oss-20b is ultra-fast.",
    )

    st.divider()
    st.info(
        "**Medical Disclaimer:** This app is an educational home-practice companion "
        "and does not replace professional advice from a Speech-Language Pathologist (SLP) or Audiologist."
    )

# --- Main Header ---
st.title("Cochlear Implant Progress & Milestone Planner")
st.write(
    "Answer the questions below about your child's hearing profile and current skills. "
    "The app will assess their **Hearing Age** milestones and generate practical, play-based home activities."
)

# --- Child Assessment Form ---
with st.form("child_assessment_form"):
    st.subheader("1. Child Profile & Implant Details")
    col1, col2, col3 = st.columns(3)

    with col1:
        child_name = st.text_input("Child's First Name", value="Aisha")
        dob = st.date_input(
            "Date of Birth",
            value=date(2024, 1, 15),
            max_value=date.today(),
        )

    with col2:
        activation_date = st.date_input(
            "CI Activation Date (First Implant)",
            value=date(2025, 6, 15),
            max_value=date.today(),
        )
        implant_type = st.selectbox(
            "Implant Configuration",
            ["Unilateral (One Ear)", "Bilateral (Both Ears)", "Bimodal (CI + Hearing Aid)"],
        )

    with col3:
        wear_hours = st.slider(
            "Average Daily Wear Time (hours/day)",
            min_value=0,
            max_value=16,
            value=10,
        )
        primary_language = st.text_input(
            "Home Language(s)",
            value="English / Urdu",
            help="Activities will be adapted to fit your home language context.",
        )

    st.divider()
    st.subheader("2. Current Skill Assessment")
    st.caption("Rate each area honestly based on what your child does consistently in daily life.")

    rating_options = ["Not Yet", "Emerging (Sometimes)", "Consistent (Most of the Time)"]

    c1, c2 = st.columns(2)
    with c1:
        q_detection = st.selectbox(
            "1. Sound Detection: Turns or reacts when their name is called or loud sounds occur (without visual cues).",
            rating_options,
            index=1,
        )
        q_ling = st.selectbox(
            "2. Ling Six Sounds: Responds to or imitates /a/, /u/, /i/, /s/, /sh/, /m/.",
            rating_options,
            index=0,
        )
        q_discrimination = st.selectbox(
            "3. Discrimination: Distinguishes between different sounds (e.g., dog bark vs. car horn, or quiet vs. loud voice).",
            rating_options,
            index=1,
        )

    with c2:
        q_comprehension = st.selectbox(
            "4. Receptive Language: Follows simple 1-step spoken directions without gestures (e.g., 'Give me the ball').",
            rating_options,
            index=0,
        )
        q_expressive = st.selectbox(
            "5. Expressive Speech: Uses vocalizations, babbling, single words, or short phrases to communicate.",
            rating_options,
            index=1,
        )
        q_social = st.selectbox(
            "6. Turn-Taking & Attention: Engages in back-and-forth play, eye contact, or shared book reading.",
            rating_options,
            index=2,
        )

    parent_notes = st.text_area(
        "Optional Notes (Favorite toys, recent wins, or specific challenges)",
        placeholder="e.g., Loves playing with toy cars and animal figures; struggles to listen in noisy rooms.",
    )

    submitted = st.form_submit_button("Assess Progress & Generate Activities", type="primary")

# --- Processing & Output ---
if submitted:
    chron_months = calculate_age_months(dob)
    hearing_months = calculate_age_months(activation_date)

    # Display Quick Metrics Banner
    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Chronological Age", format_age(chron_months))
    m2.metric("Hearing Age (Post-Activation)", format_age(hearing_months))
    m3.metric("Daily Wear Time", f"{wear_hours} hrs/day")

    if not api_key_input:
        st.error(
            "Please enter your **Groq API Key** in the left sidebar (or add it to `.env` / Streamlit Secrets) "
            "to generate the personalized milestone details and activity plan."
        )
        st.stop()

    prompt = f"""
You are a pediatric Auditory-Verbal Therapy (AVT) specialist and Speech-Language Pathologist assistant.
A parent has submitted a progress assessment for their child with a cochlear implant.

CHILD PROFILE:
- Name: {child_name}
- Chronological Age: {format_age(chron_months)} ({chron_months} months)
- Hearing Age (time since CI activation): {format_age(hearing_months)} ({hearing_months} months)
- Implant Configuration: {implant_type}
- Average Daily Wear Time: {wear_hours} hours/day
- Home Language(s): {primary_language}

SKILL ASSESSMENT RATINGS:
- Sound Detection (name/environmental sounds): {q_detection}
- Ling Six Sounds (/a/, /u/, /i/, /s/, /sh/, /m/): {q_ling}
- Sound Discrimination: {q_discrimination}
- Receptive Language (1-step directions without gestures): {q_comprehension}
- Expressive Speech: {q_expressive}
- Turn-Taking & Attention: {q_social}

PARENT NOTES:
{parent_notes if parent_notes.strip() else "None provided."}

Please provide a warm, clear, parent-friendly response structured with these exact sections:

### 1. Milestone Snapshot (Hearing Age: {format_age(hearing_months)})
- Summarize what auditory, receptive, and expressive milestones are typically expected at this **hearing age** (not just chronological age).
- Highlight the child's current strengths and the 1–2 highest-priority skills to focus on next.
- Briefly note any wear-time observation (clinicians generally recommend waking hours, ~10–12+ hours/day).

### 2. Five Personalized Daily Home Activities (5–10 mins each)
For each activity, use low-prep household items (incorporating the parent's notes/favorite toys if provided) and include:
- **Activity Name & Target Skill**
- **Materials Needed**
- **Step-by-Step Instructions**
- **AVT Strategy Used** (e.g., *Acoustic Highlighting*, *Pause & Wait*, *Auditory First / Listening Before Showing*, *Expanding*, or *Auditory Sandwich*)

### 3. Quick Tips to Share with the Speech Therapist (SLP)
- Give 3 concise bullet points the parent can bring to their next clinic appointment based on these ratings.
"""

    try:
        client = Groq(api_key=api_key_input)
        with st.spinner("Analyzing milestones and building your personalized activity plan..."):
            response = client.chat.completions.create(
                model=model_choice,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a supportive, evidence-based pediatric Auditory-Verbal Therapy (AVT) guide. "
                            "Keep advice practical, encouraging, and free of intimidating clinical jargon."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                max_tokens=2048,
            )

        result_text = response.choices[0].message.content

        st.subheader(f"Personalized Report for {child_name}")
        st.markdown(result_text)

        # Downloadable summary for clinic visits
        st.download_button(
            label="Download Report (.txt) for Speech Therapist",
            data=f"EchoStep Progress Report - {child_name} ({date.today()})\n"
                 f"Chronological Age: {format_age(chron_months)} | Hearing Age: {format_age(hearing_months)}\n"
                 f"Daily Wear Time: {wear_hours} hrs/day\n\n{result_text}",
            file_name=f"{child_name.lower().replace(' ', '_')}_ci_progress_{date.today()}.txt",
            mime="text/plain",
        )

    except Exception as e:
        st.error(f"Could not connect to Groq API: {e}")
