import openai
import streamlit as st

openai_api_key = st.sidebar.text_input("OpenAI API Key", type="password")

system_prompt = "You are in a debate about the topic eating with bare hands without spoon. You will be taking {} side of the debate."

client = openai.OpenAI(
    api_key=openai_api_key, base_url="https://api.groq.com/openai/v1"
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


def generate_response(system_prompt, history):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": system_prompt}] + history,
    )
    return response.choices[0].message.content


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


for turn in range(5):
    with st.chat_message("agent A"):
        response = generate_response(
            system_prompt.format("for"), st.session_state.messages
        )
        st.markdown(response)
    st.session_state.messages.append(
        {"role": "user", "content": "Agent FOR: {response}"}
    )

    with st.chat_message("agent B"):
        response = generate_response(
            system_prompt.format("against"), st.session_state.messages
        )
        st.markdown(response)
    st.session_state.messages.append(
        {"role": "user", "content": "Agent AGAINST: {response}"}
    )
