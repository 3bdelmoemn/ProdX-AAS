from pydantic import BaseModel,Field
from typing import List


class RequestAPI(BaseModel):
    OpernRouter_API_Key:str=Field(...,description="API Key For Remotely LLM")
    Search_API_Key:str=Field(...,description="API Key For Remotely Web Search")
    Product_Name:str=Field(...,description="Product name to Search")
    Top_Number_Recommended:int=Field(...,description="Top number of reterival products")
    Online_Stores:List[str]= Field(...,description="List of Online Stores can be search through",min_items=1)   
    Country_Name:str=Field(...,description="Country name")
    Language:str=Field(...,description="Language supported")