import os
from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI

# ---------------------------
# 1. Load environment variables
# ---------------------------
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)

# ---------------------------
# 2. Streamlit Page Setup
# ---------------------------
st.set_page_config(page_title="Interview Prep App", page_icon="🎤", layout="centered")
st.title("🎤 Interview Preparation App")
st.write("Practice for your next interview using AI-powered simulations.")
st.markdown("---")

# ---------------------------
# 3. System Prompt (Role of the AI)
# ---------------------------
system_prompt = """
You are an expert interview coach.
You ask **one question at a time**.
You adapt your questions to the role the user wants to practice.
When the user submits an answer, provide constructive, professional, and supportive feedback.
Be concise and friendly.
"""

# ---------------------------
# 4. Initialize session state variables
# ---------------------------
if "conversation" not in st.session_state:
    st.session_state.conversation = [{"role": "system", "content": system_prompt}]

if "current_question" not in st.session_state:
    st.session_state.current_question = ""

# ---------------------------
# 5. Step 1: Get interview topic
# ---------------------------
st.subheader("Step 1: Describe what you want to practice")

topic = st.text_input(
    "Example: 'Python technical interview', 'Behavioral interview', or paste a job description.'"
)

start_button = st.button("Start / Next Question")

# ---------------------------
# 6. Generate a new interview question
# ---------------------------
if start_button:
    if not OPENAI_API_KEY:
        st.error("❌ Missing OpenAI API key. Add it to your .env file as OPENAI_API_KEY.")
    elif not topic.strip():
        st.warning("Please describe what kind of interview you'd like to practice.")
    else:
        # Append the topic only if this is the first turn
        if len(st.session_state.conversation) == 1:
            st.session_state.conversation.append({"role": "user", "content": topic})

        with st.spinner("Generating your next interview question..."):
            try:
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=st.session_state.conversation
                )

                question = response.choices[0].message.content
                st.session_state.current_question = question

                # Add question to conversation history
                st.session_state.conversation.append({"role": "assistant", "content": question})

                st.markdown("### Interview Question 👇")
                st.write(question)

            except Exception as e:
                st.error(f"Error communicating with OpenAI API: {e}")

# ---------------------------
# 7. Step 2: Answer input + feedback
# ---------------------------
if st.session_state.current_question:
    st.subheader("Step 2: Type your answer")
    answer = st.text_area("Your Answer:")

    if st.button("Submit Answer"):
        if not answer.strip():
            st.warning("Please enter an answer before submitting.")
        else:
            # Append user answer to conversation
            st.session_state.conversation.append({"role": "user", "content": answer})

            with st.spinner("Generating feedback..."):
                try:
                    feedback_resp = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=st.session_state.conversation
                    )

                    feedback = feedback_resp.choices[0].message.content
                    st.session_state.conversation.append({"role": "assistant", "content": feedback})

                    st.markdown("### Feedback 👇")
                    st.write(feedback)

                    # Clear current question so next click generates a new one
                    st.session_state.current_question = ""

                except Exception as e:
                    st.error(f"Error generating feedback: {e}")
