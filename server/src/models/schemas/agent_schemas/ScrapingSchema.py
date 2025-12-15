from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from helpers import get_settings

settings = get_settings()

class ProductSpec(BaseModel):
    specification_name: Optional[str] = None
    specification_value: Optional[str] = None


class SingleExtractedProduct(BaseModel):
    page_url: Optional[str] = Field(default=None, description="Original extraction URL")
    product_title: Optional[str] = Field(default=None, description="Product title")
    product_current_price: Optional[float] = Field(default=None, description="Current price")
    product_url: Optional[str] = None
    product_image_url: Optional[str] = None
    product_original_price: Optional[float] = None
    product_discount_percentage: Optional[float] = None
    product_specs: List[ProductSpec] = Field(default_factory=list)
    agent_recommendation_rank: Optional[int] = None
    agent_recommendation_notes: List[str] = Field(default_factory=list)
    
    @field_validator('page_url', mode='before')
    @classmethod
    def set_page_url_fallback(cls, v, info):
        if not v and info.data.get('product_url'):
            return info.data['product_url']
        return v or ""
    
    @field_validator('product_discount_percentage', mode='before')
    @classmethod
    def calculate_discount(cls, v, info):
        if v is not None:
            return v
        current = info.data.get('product_current_price')
        original = info.data.get('product_original_price')
        if current and original and original > current:
            return round(((original - current) / original) * 100, 2)
        return None


class AllExtractedProducts(BaseModel):
    products: List[SingleExtractedProduct] = Field(
        default_factory=list,
        description="Successfully extracted products",
        max_items=settings.MAX_NUMBER_OF_PRODUCTS_TO_RETRIEVE,
        min_items=0
    )
    
    @field_validator('products', mode='after')
    @classmethod
    def filter_valid_products(cls, products):
        return [p for p in products if p.product_title and p.product_current_price]