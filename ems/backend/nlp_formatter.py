from typing import List, Dict


def format_response(filters: dict, rows: List[Dict], building_id: str) -> str:
    metric = filters.get("metric")

    if not rows:
        return f"No data found for Building {building_id} with the given filters."

    # special error case
    if "message" in rows[0]:
        return rows[0]["message"]

    if metric == "consumption":
        total = rows[0].get("total_consumption_kw")
        if total is None:
            return f"Could not calculate consumption for Building {building_id}."
        return (
            f"The total power consumption for Building {building_id} "
            f"is {total} kW for the selected period."
        )

    if metric == "raw_data":
        count = len(rows)
        return (
            f"I found {count} EMS records for Building {building_id} "
            f"matching your query."
        )

    return (
        "I processed your query, but the metric type was unclear. "
        "Try asking about 'consumption' or 'show data'."
    )
