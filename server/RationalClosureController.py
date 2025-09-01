from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from RationalClosureService import RationalClosureService, RationalClosureError
from models import (
    KnowledgeBaseRequest,
    QueryRequest,
    BaseRankResponse,
    QueryResponse,
    HealthResponse,
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter()
service = RationalClosureService()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        status_info = service.get_service_status()
        return HealthResponse(**status_info)
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service is not healthy"
        )


@router.post("/generate-base-rank", response_model=BaseRankResponse)
async def generate_base_rank(req: KnowledgeBaseRequest):
    """Generate base rank from knowledge base"""
    try:
        logger.info(f"Received knowledge base request with {len(req.knowledge_base)} entries")
        base_rank_entries, grouped_ranks = service.compute_base_rank(req.knowledge_base)
        response = BaseRankResponse(
            base_rank=base_rank_entries,
            total_entries=len(base_rank_entries),
            grouped_by_rank=grouped_ranks
        )
        
        logger.info(f"Successfully generated base rank with {len(base_rank_entries)} entries")
        return response
        
    except RationalClosureError as e:
        logger.error(f"Rational closure error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in generate_base_rank: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred"
        )


@router.post("/ask-query", response_model=QueryResponse)
async def ask_query(req: QueryRequest):
    """Ask a query to the knowledge base"""
    try:
        logger.info(f"Received query request: {req.query}")
        
        result, explanation, confidence = service.compute_rational_closure_entailment(req.query)
        response = QueryResponse(
            result=result,
            explanation=explanation,
            confidence=confidence
        )
        
        logger.info(f"Query result: {result}, confidence: {confidence}")
        return response
        
    except RationalClosureError as e:
        logger.error(f"Rational closure error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in ask_query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred"
        )

