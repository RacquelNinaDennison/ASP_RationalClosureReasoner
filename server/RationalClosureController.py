from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from RationalClosureService import RationalClosureService, RationalClosureError
from models import (
    KnowledgeBaseRequest,
    QueryRequest,
    BaseRankResponse,
    QueryResponse,
    ErrorResponse,
    HealthResponse,
)
import logging
from datetime import datetime

# Configure logging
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
        
        # Compute base rank
        base_rank_entries, grouped_ranks = service.compute_base_rank(req.knowledge_base)
        
        # Prepare response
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
        
        # Compute entailment
        result, explanation, confidence = service.compute_rational_closure_entailment(req.query)
        
        # Prepare response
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


@router.get("/validate-format")
async def validate_format(entry: str):
    """Validate the format of a knowledge base entry or query"""
    try:
        from RationalClosureService import RationalClosureService
        temp_service = RationalClosureService()
        
        # Try to determine if it's a knowledge base entry or query
        if entry.startswith(('defeasible(', 'classical(')):
            is_valid = temp_service._validate_knowledge_base_entry(entry)
            entry_type = "knowledge base entry"
        else:
            is_valid = temp_service._validate_query_format(entry)
            entry_type = "query"
        
        return {
            "entry": entry,
            "type": entry_type,
            "is_valid": is_valid,
            "message": f"Entry is a valid {entry_type}" if is_valid else f"Entry is not a valid {entry_type}"
        }
        
    except Exception as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation failed: {str(e)}"
        )


@router.exception_handler(RationalClosureError)
async def rational_closure_exception_handler(request, exc):
    """Custom exception handler for RationalClosureError"""
    error_response = ErrorResponse(
        error=str(exc),
        details="A rational closure computation error occurred",
        timestamp=datetime.now().isoformat()
    )
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=error_response.dict()
    )


@router.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    error_response = ErrorResponse(
        error="Internal server error",
        details="An unexpected error occurred",
        timestamp=datetime.now().isoformat()
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.dict()
    )
