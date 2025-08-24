from fastapi import APIRouter
from RationalClosureService import RationalClosureService
from models import (
    KnowledgeBaseRequest,
    QueryRequest,
    BaseRankResponse,
    QueryResponse,
)

router = APIRouter()
service = RationalClosureService()


@router.post("/generate-base-rank", response_model=BaseRankResponse)
def generate_base_rank(req: KnowledgeBaseRequest):
    base_rank = service.compute_base_rank(req.knowledge_base)
    return {"base_rank": base_rank}


@router.post("/ask-query", response_model=QueryResponse)
def ask_query(req: QueryRequest):
    result = service.compute_rational_closure_entailment(req.query)
    return {"result": result}
