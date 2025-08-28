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
    print("Received knowledge base:", req.knowledge_base)
    base_rank = service.compute_base_rank(req.knowledge_base)
    base_rank_list = [r.strip() for r in base_rank.split(". ") if r.strip()]
    print("Sending knowledge base:", base_rank_list)
    return {"base_rank": base_rank_list}
   


@router.post("/ask-query", response_model=QueryResponse)
def ask_query(req: QueryRequest):
    print("Received query:", req.query)
    result = service.compute_rational_closure_entailment(req.query)
    return {"result": result}
