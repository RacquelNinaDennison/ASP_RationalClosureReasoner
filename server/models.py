from pydantic import BaseModel
from typing import List


class KnowledgeBaseRequest(BaseModel):
    knowledge_base: List[str]


class QueryRequest(BaseModel):
    query: str


class BaseRankResponse(BaseModel):
    base_rank: List[str]


class QueryResponse(BaseModel):
    result: bool  
