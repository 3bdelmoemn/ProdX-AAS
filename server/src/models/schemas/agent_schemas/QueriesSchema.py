from pydantic import BaseModel, Field
from typing import List
from helpers import get_settings

settings = get_settings()

class SuggestedSearchQueriesSchema(BaseModel):
    """Suggested search queries"""
    queries: List[str] = Field(
        ..., 
        description="Precise search queries list",
        min_length=settings.MIN_NUMBER_OF_QUERIES_GENERATED,
        max_length=settings.MAX_NUMBER_OF_QUERIES_GENERATED
    )