from pydantic import BaseModel, Field
from typing import List

class ResearchReport(BaseModel):
    topic: str
    key_findings: list[str] = Field(description="Bullet points of factual data")
    sources: list[str]
    raw_data_summary: str

class FinalArticle(BaseModel):
    title: str
    content: str
    word_count: int
