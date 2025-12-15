from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        )
    # ================App Info==================
    APP_NAME:str="ProdX-AAS"
    APP_VERSION:str="0.1.0"

    # ===============LLM Config==================
  
    OPENAI_API_KEY:str=None
    OPENAI_MODEL_ID_NORMAL:str=None
    OPENAI_MODEL_ID_SEARCH:str=None
    
    OPENAI_BASE_URL:str=None
    
    OLLAMA_API_KEY:str=None
    OLLAMA_MODEL_ID:str=None
    OLLAMA_BASE_URL:str=None
    
    
    TEMPERATURE:float=0.0
    MAX_TOKENS:int=1024

    # ==============TOOLS Config=================
    SEARCH_QUERY_TOOL_API_KEY:str=None
    SCRAPER_API_KEY:str=None
    #============output config==================
    MAX_NUMBER_OF_QUERIES_GENERATED:int=20
    MIN_NUMBER_OF_QUERIES_GENERATED:int=10
    
    MAX_NUMBER_OF_PAGES_TO_SEARCH:int=2
    MIN_NUMBER_OF_PAGES_TO_SEARCH:int=1
    SCORE_THRESHOLD:float=.3
    
    MAX_NUMBER_OF_PRODUCTS_TO_RETRIEVE:int=20
    MIN_NUMBER_OF_PRODUCTS_TO_RETRIEVE:int=1

def get_settings()->Settings:
    return Settings()