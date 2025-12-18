from pydantic import BaseModel
from typing import List, Optional

class QueryRequest(BaseModel):
    prompt: str

class QueryResponse(BaseModel):
    message: str
    company: str
    prompt: str
    documents: str
    document_origin: str