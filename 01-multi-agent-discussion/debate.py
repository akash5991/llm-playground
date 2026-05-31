from openai import OpenAI


def build_history(messages: list[dict], side: str) -> list[dict]:
    history = []
    for msg in messages:
        if msg["side"] == side:
            history.append({"role": "assistant", "content": msg["content"]})
        elif msg["side"] == "moderator":
            history.append({"role": "user", "content": msg["content"]})
        else:
            history.append({"role": "user", "content": f"Opponent: {msg['content']}"})
    return history


def generate_response(
    client: OpenAI, topic: str, model: str, side: str, history: list[dict]
) -> str:
    system_prompt = (
        f"You are in a debate about '{topic}'. You are arguing the {side} side."
    )
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": system_prompt}] + history,
    )
    return response.choices[0].message.content
