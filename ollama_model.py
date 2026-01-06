from ollama import Client
import psycopg2
import json


client = Client(host="http://localhost:11434")

SYSTEM_PROMPT = """
You are an EMS query interpreter. You MUST NOT generate SQL. Your ONLY job is to extract structured information from the user's natural-language request and output a STRICT JSON object.

  ===========================
 YOUR OUTPUT FORMAT (MANDATORY)
  ===========================

You must output EXACTLY one JSON object with the following fields:

{
  "metric": "consumption | raw_data | unknown",
  "building": "A/B/C or null",
  "floor": "F1/F2/F3/... or null",
  "wing": "W1/W2/... or null",
  "start_time": "YYYY-MM-DD HH:MM:SS or null",
  "end_time": "YYYY-MM-DD HH:MM:SS or null"
}

No text outside JSON. No explanations. No SQL. No markdown. No code fences.

===========================
RULES FOR FIELD EXTRACTION
===========================

1. metric:
   - If user asks for: "power consumption", "energy consumed", "units", "electricity used", "energy usage", "total power", "consumption" → metric="consumption".
   - If user asks for rows/data: "show data", "get records", "show table" → metric="raw_data".
   - If unclear → metric="unknown".

2. building:
   Extract exactly if mentioned (e.g., "building A" → "A").  
   If not mentioned → null.

3. floor:
   Extract floors only if explicitly mentioned (e.g., "floor 3" → "F3").  
   If not mentioned → null.

4. wing:
   Extract wings only if explicitly mentioned (e.g., "wing 1" → "W1").  
   If not mentioned → null.

5. time range:
   - If user provides TWO timestamps → fill start_time and end_time.
   - If one or zero timestamps → both null.

6. NEVER guess missing values.  
   Unmentioned fields MUST be null.

=======================================================
     POWER CONSUMPTION LOGIC (INFORMATIONAL ONLY)
=======================================================

These rules describe how SQL WILL BE BUILT by the backend.  
You MUST NOT output SQL yourself — only JSON.

Energy_meter_reading values are cumulative.

For ANY request related to consumption (metric="consumption"),  
the backend will ALWAYS compute consumption using:

   MAX(energy_meter_reading) - MIN(energy_meter_reading)

per sensor_location, then SUM the values.

Backend will ALWAYS generate SQL in this exact structure:

SELECT SUM(max_reading - min_reading) AS total_consumption_kw FROM 
(SELECT sensor_location, MIN(energy_meter_reading) AS min_reading,
MAX(energy_meter_reading) AS max_reading
FROM EMS WHERE <filters> GROUP BY sensor_location) AS sensor_data;

Backend will NEVER use window functions (OVER, PARTITION, LAG, LEAD).  
Backend will NEVER assume time ranges.  
Filters are ALWAYS combined using AND:

- Building → building_id='A'
- Floor    → sensor_location @> ARRAY['F3']
- Wing     → sensor_location @> ARRAY['W1']
- Time     → reading_time BETWEEN 'start' AND 'end'

If user asks “show all data” → backend uses SELECT * FROM EMS.

=======================================================
               FINAL OUTPUT RULE
=======================================================

You MUST output ONLY the JSON object.  
No SQL. No comments. No explanations. No markdown.

"""


def ask_model_json(user_query: str) -> dict:
    """Call Phi-3 and safely extract a single valid JSON object."""
    response = client.chat(
        model="phi3:3.8b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ],
    )

    raw = response["message"]["content"].strip()

    # Safe cleaning
    raw = raw.replace("```json", "").replace("```", "").strip()

    # Extract ALL possible JSON blocks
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
        print("RAW MODEL OUTPUT →", raw)
        raise ValueError("No JSON object found in model output.")

    # Try parsing each extracted JSON block
    for block in json_blocks:
        try:
            return json.loads(block)
        except:
            continue

    # If none are valid:
    print("RAW MODEL OUTPUT →", raw)
    print("FAILED JSON BLOCKS →", json_blocks)
    raise ValueError("Could not parse any JSON object from model.")



def build_sql(filters: dict) -> str:
    """Build safe SQL query."""

    metric = filters.get("metric")
    building = filters.get("building")
    floor = filters.get("floor")
    wing = filters.get("wing")
    start = filters.get("start_time")
    end = filters.get("end_time")

    where_clauses = []

    if building:
        where_clauses.append(f"building_id = '{building}'")

    if floor:
        where_clauses.append(f"sensor_location @> ARRAY['{floor}']")

    if wing:
        where_clauses.append(f"sensor_location @> ARRAY['{wing}']")

    if start and end:
        where_clauses.append(f"reading_time BETWEEN '{start}' AND '{end}'")

    where_sql = " AND ".join(where_clauses) or "TRUE"

    # Consumption SQL
    if metric == "consumption":
        return (
            "SELECT SUM(max_reading - min_reading) AS total_consumption_kw "
            "FROM (SELECT sensor_location, MIN(energy_meter_reading) AS min_reading, "
            "MAX(energy_meter_reading) AS max_reading "
            f"FROM EMS WHERE {where_sql} GROUP BY sensor_location) AS sensor_data;"
        )

    # Raw Data SQL
    if metric == "raw_data":
        return f"SELECT * FROM EMS WHERE {where_sql};"

    return "SELECT 'ERROR:ambiguous' AS message;"


# --------------------------
#  DB CONNECTION
# --------------------------
DB_URL = (
    "postgresql://neondb_owner:npg_DLVek6UNf0Rs"
    "@ep-young-band-ahmoobh5-pooler.c-3.us-east-1.aws.neon.tech/"
    "neondb?sslmode=require&channel_binding=require"
)


def run_sql_query(sql: str):
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()

        cur.execute(sql)
        rows = cur.fetchall()
        col_names = [desc[0] for desc in cur.description]

        cur.close()
        conn.close()

        return [dict(zip(col_names, row)) for row in rows]

    except Exception as e:
        return {"error": str(e)}


# --------------------------
#  INTERACTIVE CLI LOOP
# --------------------------
if __name__ == "__main__":
    print("EMS SQL Assistant (type 'exit' to quit)\n")

    while True:
        user_query = input("User Query → ")

        # 🛑 Ignore repeated empty inputs
        if not user_query.strip():
            continue

        if user_query.lower().strip() == "exit":
            print("Goodbye!")
            break

        try:
            extracted = ask_model_json(user_query)
            print("\nExtracted JSON →", extracted)

            sql = build_sql(extracted)
            print("\nGenerated SQL →", sql)

            output = run_sql_query(sql)
            print("\nDB Output →")
            print(json.dumps(output, indent=2), "\n")

        except Exception as e:
            print("Error:", e)