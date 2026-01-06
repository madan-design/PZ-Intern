import json
from ollama import Client

from backend.config import OLLAMA_HOST
from backend.system_prompt import SYSTEM_PROMPT

client = Client(host=OLLAMA_HOST)


def ask_model_json(user_query: str) -> dict:
    """
    Call Ollama (phi3) and safely extract a single valid JSON object.
    Removes any comments the model might add.
    """
    response = client.chat(
        model="phi3:3.8b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ],
    )

    raw = response["message"]["content"].strip()

    # Remove markdown fences
    raw = raw.replace("```json", "").replace("```", "").strip()

    # Remove // comments if the model adds them
    cleaned_lines = []
    for line in raw.splitlines():
        if "//" in line:
            line = line.split("//")[0].rstrip()
        cleaned_lines.append(line)
    raw = "\n".join(cleaned_lines)

    # Extract JSON by counting braces
    json_blocks = []
    temp = ""
    depth = 0

    for ch in raw:
        if ch == "{":
            depth += 1
        if depth > 0:
            temp += ch
        if ch == "}":
            depth -= 1
            if depth == 0:
                json_blocks.append(temp)
                temp = ""

    if not json_blocks:
        raise ValueError(f"No JSON object found in model output:\n{raw}")

    for block in json_blocks:
        try:
            return json.loads(block)
        except Exception:
            continue

    raise ValueError(f"Could not parse any JSON object from model output:\n{json_blocks}")
