import openai
import streamlit as st

openai_api_key = st.sidebar.text_input("OpenAI API Key", type="password")

topic = "eating with bare hands without spoon"


def build_history(messages, side):
    history = []
    for msg in messages:
        if msg["side"] == "moderator":
            history.append({"role": "user", "content": msg["content"]})
        elif msg["side"] == side:
            history.append({"role": "assistant", "content": msg["content"]})
        else:
            history.append({"role": "user", "content": f"Opponent: {msg['content']}"})
    return history


# Initialize chat history

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "content": f"Begin the debate about: {topic}. Make your opening argument in 2-3 sentences.",
            "side": "moderator",
        }
    ]


def generate_response(side, history):
    system_prompt = f"You are in a debate about the topic {topic} . You will be taking {side} side of the debate."
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": system_prompt}] + history,
    )
    return response.choices[0].message.content


for message in st.session_state.messages:
    with st.chat_message(message["side"]):
        st.markdown(message["content"])


if "debate_done" not in st.session_state:
    st.session_state.debate_done = False

if not openai_api_key:
    st.warning("Please enter your API key in the sidebar to start.")
    st.stop()

client = openai.OpenAI(
    api_key=openai_api_key, base_url="https://api.groq.com/openai/v1"
)

if not st.session_state.debate_done and st.button("Start Debate"):
    try:
        for turn in range(5):
            history = build_history(st.session_state.messages, "for")
            response = generate_response("for", history)
            st.session_state.messages.append({"content": response, "side": "for"})
            with st.chat_message("Agent FOR"):
                st.markdown(response)

            history = build_history(st.session_state.messages, "against")
            response = generate_response("against", history)
            st.session_state.messages.append({"content": response, "side": "against"})
            with st.chat_message("Agent AGAINST"):
                st.markdown(response)

        st.session_state.debate_done = True
    except openai.AuthenticationError:
        st.error("Invalid API key. Please check your key and try again.")
    except openai.APIError as e:
        st.error(f"API error: {e}")
