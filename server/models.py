from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum


class QueryType(str, Enum):
    DEFEASIBLE = "defeasible"
    CLASSICAL = "classical"


class KnowledgeBaseRequest(BaseModel):
    knowledge_base: List[str] = Field(..., min_items=1, description="List of knowledge base entries")
    
    @validator('knowledge_base')
    def validate_knowledge_base(cls, v):
        if not v:
            raise ValueError('Knowledge base cannot be empty')
        return v


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Query to evaluate")
    
    @validator('query')
    def validate_query(cls, v):
        if not v.strip():
            raise ValueError('Query cannot be empty')
        return v


class BaseRankResponse(BaseModel):
    base_rank: List[str] = Field(..., description="Computed base rank entries")
    total_entries: int = Field(..., description="Total number of base rank entries")
    grouped_by_rank: Dict[str, List[str]] = Field(..., description="Entries grouped by rank")


class QueryResponse(BaseModel):
    result: bool = Field(..., description="Query entailment result")
    explanation: Optional[str] = Field(None, description="Explanation of the result")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score")


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    details: Optional[str] = Field(None, description="Additional error details")
    timestamp: str = Field(..., description="Error timestamp")


class HealthResponse(BaseModel):
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    timestamp: str = Field(..., description="Current timestamp")  
