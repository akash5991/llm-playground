import openai
import streamlit as st

openai_api_key = st.sidebar.text_input("OpenAI API Key", type="password")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


def generate_response(input_text):
    client = openai.OpenAI(
        api_key=openai_api_key, base_url="https://api.groq.com/openai/v1"
    )

    response = client.responses.create(model="llama-3.3-70b-versatile", input=prompt)
    return response


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("What is up?"):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

response = generate_response(prompt)

# print(response.output[1].output)
with st.chat_message("assistant"):
    st.markdown(response.output_text)

st.session_state.messages.append({"role": "assistant", "content": response.output_text})
