from typing import Any, Dict, List, Optional
from pydantic import BaseModel

# -------- AUTH ----------

class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# -------- EMS QUERY ----------

class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    sql_used: str                # REQUIRED
    filters: Dict[str, Any]      # REQUIRED
    result: List[Any]            # REQUIRED, list of DB rows
    nlp_answer: str              # REQUIRED, final NLP output
