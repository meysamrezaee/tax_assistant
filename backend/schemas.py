# backend/schemas.py

from pydantic import BaseModel, Field
from typing import List, Optional

"""class Source(BaseModel):
    file: str
    page: int"""

class Source(BaseModel):
    title: str
    location: str

class LLMResponse(BaseModel):
    response: str
    sources: List[Source]

class PromptRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        description="User prompt"
    )

class ModelSelectRequest(BaseModel):
    model: str