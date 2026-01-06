from fastapi import APIRouter, Depends
from backend.auth import get_current_user
from backend.llm import ask_model_json
from backend.query_builder import build_sql
from backend.database import run_query
from backend.ai_formatter import generate_nlp_answer
from backend.models import QueryRequest, QueryResponse

router = APIRouter(prefix="/ems", tags=["ems"])


@router.post("/query", response_model=QueryResponse)
def query_ems(req: QueryRequest, user: dict = Depends(get_current_user)):
    user_query = req.query

    # ------------------ 1. Extract Filters using LLM ------------------
    filters = ask_model_json(user_query)

    # ------------------ 2. Build SQL (with user building security) ----
    sql = build_sql(
        filters=filters,
        allowed_building=user["building"],
        user_query=user_query
    )

    # -------- Identity question: respond without SQL --------
    if sql == "IDENTITY_QUERY":
        answer = f"Your building ID is {user['building']}."
        return {
            "sql_used": "N/A",
            "filters": filters,
            "result": [],
            "nlp_answer": answer
        }

    # ------------------ 3. Run SQL --------------------------
    rows = run_query(sql)

    # ------------------ 4. Generate NLP answer using LLM ----
    nlp_text = generate_nlp_answer(
        user_query=user_query,
        filters=filters,
        rows=rows,
        building_id=user["building"]
    )

    # ------------------ 5. Return response ------------------
    return {
        "sql_used": sql,
        "filters": filters,
        "result": rows,
        "nlp_answer": nlp_text
    }
