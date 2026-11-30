from test_pydantics import BaseModel, Field, ValidationError
from datetime import date 


# Pydantic 

class Article(BaseModel):
    title : str
    url: str
    published : date
    tags : list[str] = Field(default_factory=list())
    relevance_score : int = Field(..., ge= 0 , le= 10, description="the rank of article how go it is.")
    

a = Article(title="AI in CRE", url = "www.ai.com", published="2025-05-31", tags= ["ai", "jll"], relevance_score= 3)

    
print(a.model_json_schema())