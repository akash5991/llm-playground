import openai
import streamlit as st

from config import BASE_URL, NUM_TURNS, TOPIC
from debate import build_history, generate_response


def render_setup():
    st.title("AI Debate Arena")
    st.write("Enter your API key to load available models, then click **OK** to start.")

    base_url = st.text_input("Provider URL", value=BASE_URL)
    api_key = st.text_input("API Key", type="password")

    if api_key and base_url and st.button("Load Models"):
        with st.spinner("Fetching models..."):
            try:
                tmp_client = openai.OpenAI(api_key=api_key, base_url=base_url)
                models = tmp_client.models.list()
                st.session_state.available_models = sorted(m.id for m in models.data)
                st.session_state.pending_api_key = api_key
                st.session_state.pending_base_url = base_url
            except openai.AuthenticationError:
                st.error("Invalid API key.")
                st.session_state.pop("available_models", None)
            except openai.APIError as e:
                st.error(f"API error: {e}")
                st.session_state.pop("available_models", None)

    if st.session_state.get("available_models"):
        selected_model = st.selectbox("Select Model", st.session_state.available_models)

        if st.button("OK", type="primary"):
            st.session_state.api_key = st.session_state.pending_api_key
            st.session_state.base_url = st.session_state.pending_base_url
            st.session_state.model = selected_model
            st.session_state.page = "debate"
            st.rerun()


def render_debate():
    st.title(f"Debate: {TOPIC}")

    client = openai.OpenAI(
        api_key=st.session_state.api_key, base_url=st.session_state.base_url
    )

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "side": "moderator",
                "content": f"Begin the debate about: {TOPIC}. Make your opening argument in 2-3 sentences.",
            }
        ]

    if "debate_done" not in st.session_state:
        st.session_state.debate_done = False

    for message in st.session_state.messages:
        with st.chat_message(message["side"]):
            st.markdown(message["content"])

    if not st.session_state.debate_done and st.button("Start Debate"):
        try:
            for _ in range(NUM_TURNS):
                for side in ("for", "against"):
                    history = build_history(st.session_state.messages, side)
                    response = generate_response(
                        client, TOPIC, st.session_state.model, side, history
                    )
                    st.session_state.messages.append(
                        {"side": side, "content": response}
                    )
                    with st.chat_message(side.upper()):
                        st.markdown(response)

            st.session_state.debate_done = True

        except openai.AuthenticationError:
            st.error("Invalid API key. Please go back and re-enter your key.")
        except openai.APIError as e:
            st.error(f"API error: {e}")


# --- Router ---

if "page" not in st.session_state:
    st.session_state.page = "setup"

if st.session_state.page == "setup":
    render_setup()
else:
    render_debate()
