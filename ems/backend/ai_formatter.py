import json
from ollama import Client
from backend.config import OLLAMA_HOST

client = Client(host=OLLAMA_HOST)

SYSTEM_NLP_PROMPT = """
You are an EMS assistant.

Your job:
- Read the user's query, extracted filters, and database rows.
- Give a short, direct answer (1–2 sentences).
- Only use actual DB values. Do NOT add extra assumptions.
- If the DB result is empty, say "No data found for the given filters."
- If the query cannot be answered with available metrics, say it clearly.
- Do NOT write long explanations.
- Do NOT repeat the user's query.
- Do NOT produce SQL or JSON.

Your response must be:
- Simple
- Short
- Professional
- Easy to read
"""


def generate_nlp_answer(user_query: str, filters: dict, rows: list, building_id: str) -> str:

    model_input = f"""
User Query:
{user_query}

Building ID:
{building_id}

Filters:
{json.dumps(filters, indent=2)}

Database Output:
{json.dumps(rows, indent=2)}
"""

    response = client.chat(
        model="phi3:3.8b",
        messages=[
            {"role": "system", "content": SYSTEM_NLP_PROMPT},
            {"role": "user", "content": model_input},
        ],
    )

    return response["message"]["content"].strip()
