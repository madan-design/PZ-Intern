# backend/query_builder.py

def is_identity_question(text: str) -> bool:
    """
    Identity questions should ONLY trigger when user explicitly asks
    about building identity. Not when they say "my building" inside
    another unrelated query.
    """
    text = text.lower().strip()

    strong_patterns = [
        "what is my building",
        "what is the id of my building",
        "what's my building id",
        "building id",
        "my building id",
        "which building am i in",
        "tell my building id",
        "tell me my building id",
        "identify my building",
        "what building do i belong to",
    ]

    # Exact or near-exact match
    return any(p in text for p in strong_patterns)


def build_sql(filters: dict, allowed_building=None, user_query: str = "") -> str:
    
    # ---- IDENTITY QUESTIONS (NO SQL NEEDED) ----
    if is_identity_question(user_query):
        return "IDENTITY_QUERY"

    metric = filters.get("metric")
    building = filters.get("building")
    floor = filters.get("floor")
    wing = filters.get("wing")
    start = filters.get("start_time")
    end = filters.get("end_time")

    # Enforce building security
    if allowed_building:
        building = allowed_building

    # Normalize
    if floor:
        floor = floor.upper()
    if wing:
        wing = wing.upper()
    if building:
        building = building.upper()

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

    # ----- METRIC: consumption -----
    if metric == "consumption":
        return (
            "SELECT SUM(max_reading - min_reading) AS total_consumption_kw "
            "FROM (SELECT sensor_location, MIN(energy_meter_reading) AS min_reading, "
            "MAX(energy_meter_reading) AS max_reading "
            f"FROM EMS WHERE {where_sql} GROUP BY sensor_location) AS sensor_data;"
        )

    # ----- METRIC: raw_data -----
    if metric == "raw_data":
        return f"SELECT * FROM EMS WHERE {where_sql};"

    # ----- METRIC: wing_count -----
    if metric == "wing_count":
        return (
            "SELECT COUNT(DISTINCT sensor_location[2]) AS wing_count "
            f"FROM EMS WHERE {where_sql};"
        )

    # ----- METRIC: floor_count -----
    if metric == "floor_count":
        return (
            "SELECT COUNT(DISTINCT sensor_location[1]) AS floor_count "
            f"FROM EMS WHERE {where_sql};"
        )

    # ----- METRIC: building_count -----
    if metric == "building_count":
        # If building is enforced, limit to that; otherwise full
        if building:
            return (
                "SELECT COUNT(DISTINCT building_id) AS building_count "
                f"FROM EMS WHERE {where_sql};"
            )
        else:
            return "SELECT COUNT(DISTINCT building_id) AS building_count FROM EMS;"

    # Fallback
    return "SELECT 'ERROR:unknown_metric' AS message;"
