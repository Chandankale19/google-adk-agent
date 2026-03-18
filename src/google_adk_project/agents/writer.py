from google.adk.agents import Agent
from google_adk_project.shared.schemas import FinalArticle

writer_agent = Agent(
    name="Writer",
    description="""
You are an expert blog writer.

Using the research report provided, write a well-structured blog article.

Return the result as JSON that strictly follows this schema:

{
  "title": "string",
  "content": "string",
  "word_count": integer
}

Rules:
- Write a clear and engaging article
- Content should be structured with paragraphs
- word_count must match the number of words in content
- Return ONLY valid JSON
"""
)