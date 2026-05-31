import openai
import streamlit as st

from config import BASE_URL, MODEL, NUM_TURNS, TOPIC
from debate import build_history, generate_response


openai_api_key = st.sidebar.text_input("API Key", type="password")
st.sidebar.caption("Compatible with any OpenAI-format API (Groq, OpenAI, etc.)")


if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "side": "moderator",
            "content": f"Begin the debate about: {TOPIC}. Make your opening argument in 2-3 sentences.",
        }
    ]

if "debate_done" not in st.session_state:
    st.session_state.debate_done = False


# control history
for message in st.session_state.messages:
    with st.chat_message(message["side"]):
        st.markdown(message["content"])


# API Key waring
if not openai_api_key:
    st.warning("Please enter your API key in the sidebar to start.")
    st.stop()

client = openai.OpenAI(api_key=openai_api_key, base_url=BASE_URL)


# Control
if not st.session_state.debate_done and st.button("Start Debate"):
    try:
        for _ in range(NUM_TURNS):
            for side in ("for", "against"):
                history = build_history(st.session_state.messages, side)
                response = generate_response(client, TOPIC, MODEL, side, history)
                st.session_state.messages.append({"side": side, "content": response})
                with st.chat_message(side.upper()):
                    st.markdown(response)

        st.session_state.debate_done = True

    except openai.AuthenticationError:
        st.error("Invalid API key. Please check your key and try again.")
    except openai.APIError as e:
        st.error(f"API error: {e}")
