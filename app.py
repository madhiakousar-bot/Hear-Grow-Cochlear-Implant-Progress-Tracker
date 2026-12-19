
import streamlit as st
from groq import Groq
import os

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# --------------------------------
# API CONFIGURATION
# --------------------------------

st.sidebar.title("⚙️ Settings")

api_key = st.sidebar.text_input(
    "Enter your Groq API Key",
    type="password"
)

model = st.sidebar.selectbox(
    "Select AI Model",
    [
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-20b"
    ]
)

# --------------------------------
# APPLICATION HEADER
# --------------------------------

st.title("🤖 AI Assistant")
st.caption("Powered by Streamlit and Groq API")

st.markdown("---")

# --------------------------------
# SESSION STATE
# --------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# --------------------------------
# CHAT HISTORY
# --------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --------------------------------
# CLEAR CHAT
# --------------------------------

if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# --------------------------------
# CHAT INPUT
# --------------------------------

user_input = st.chat_input("Ask me anything...")

if user_input:

    if not api_key:
        st.warning("Please enter your Groq API key.")
        st.stop()

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate AI response
    try:
        client = Groq(api_key=api_key)

        with st.chat_message("assistant"):

            with st.spinner("AI is thinking..."):

                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a helpful AI assistant. "
                                "Give accurate, clear and useful answers."
                            )
                        }
                    ] + st.session_state.messages,
                    temperature=0.7,
                    max_tokens=2048
                )

                assistant_response = (
                    response.choices[0].message.content
                )

                st.markdown(assistant_response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_response
        })

    except Exception as e:
        st.error(f"Something went wrong: {str(e)}")

# --------------------------------
# FOOTER
# --------------------------------

st.markdown("---")
st.caption("Built with Python, Streamlit and Groq")
