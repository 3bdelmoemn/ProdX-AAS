from crewai import LLM
from helpers import get_settings
settings = get_settings()

def create_llm(
    model,
    base_url,
    api_key,
    temperature=settings.TEMPERATURE,                          
    max_tokens=settings.MAX_TOKENS, 
    )->LLM:
    return LLM(
    model=model,          
    base_url=base_url,        
    api_key=api_key,
    temperature=temperature,                          
    max_tokens=max_tokens,                          
    top_p=0.9,                                
    frequency_penalty=0.0,                    
    presence_penalty=0.0
        
    )

llm_ollama = LLM(
    model=settings.OLLAMA_MODEL_ID,
    base_url=settings.OLLAMA_BASE_URL,
    api_key=settings.OLLAMA_API_KEY,
    temperature=settings.TEMPERATURE,                          
    max_tokens=settings.MAX_TOKENS,       
    num_predict=2048,       
    num_ctx=4096,           
    num_gpu=-1,             
    num_thread=12,          
    num_batch=512,          
    repeat_penalty=1.1,     
    top_k=30,               
    top_p=0.85,             
    stream=False,           
)

llm_gpt_4 = LLM(
    model=settings.OPENAI_MODEL_ID_NORMAL,          
    base_url=settings.OPENAI_BASE_URL,        
    api_key=settings.OPENAI_API_KEY,
    temperature=settings.TEMPERATURE,                          
    max_tokens=settings.MAX_TOKENS,                          
    top_p=0.9,                                
    frequency_penalty=0.0,                    
    presence_penalty=0.0,                     
)

llm_gpt_4_s = LLM(
    model=settings.OPENAI_MODEL_ID_SEARCH,          
    base_url=settings.OPENAI_BASE_URL,        
    api_key=settings.OPENAI_API_KEY,
    temperature=settings.TEMPERATURE,                          
    max_tokens=settings.MAX_TOKENS,                          
    top_p=0.9,                                
    frequency_penalty=0.0,                    
    presence_penalty=0.0,  )