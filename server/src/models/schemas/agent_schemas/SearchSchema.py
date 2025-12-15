from pydantic import BaseModel, Field
from typing import List, Optional
from helpers import get_settings

settings = get_settings()

class PageSchema(BaseModel):
    """Single search result page"""
    url: str = Field(..., description="Page URL")
    search_query: str = Field(..., description="Search query used")
    title: Optional[str] = Field(None, description="Page title")
    content: Optional[str] = Field(None, description="Page snippet")
    score: Optional[float] = Field(None, description="Relevance score")


class SearchSchema(BaseModel):
    """Search results list"""
    pages: List[PageSchema] = Field(
        default_factory=list,
        description="Validated pages list - returns available results",
        min_items=1,  
        max_items=settings.MAX_NUMBER_OF_QUERIES_GENERATED * settings.MAX_NUMBER_OF_PAGES_TO_SEARCH
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "pages": [
                    {
                        "url": "https://amazon.eg/product1",
                        "search_query": "Dell laptop",
                        "title": "Dell Inspiron 15 3520",
                        "content": "Best laptop for students...",
                        "score": 0.95
                    },
                    {
                        "url": "https://amazon.eg/product2",
                        "search_query": "Dell laptop",
                        "title": "Dell Vostro 3510",
                        "content": "Business laptop...",
                        "score": 0.88
                    }
                ]
            }
        }