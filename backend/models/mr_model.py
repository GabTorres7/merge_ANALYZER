from pydantic import BaseModel, Field
from typing import List, Optional

class ChangedFile(BaseModel):
    filename: str
    status: str # added, modified, removed
    patch: str # the git diff format

class MergeRequestPayload(BaseModel):
    repository_name: str
    branch_name: str
    author: str
    changed_files: List[ChangedFile]

class FeedbackPoint(BaseModel):
    filename: str = Field(description="The file where the issue was found")
    line: Optional[int] = Field(description="The specific line number, if applicable", default=None)
    issue_description: str = Field(description="Description of the issue or inconsistency")
    suggestion: str = Field(description="Actionable suggestion to improve")

class AIAnalysisResult(BaseModel):
    score: int = Field(description="A score from 0 to 100 on code quality and adherence to rules")
    status: str = Field(description="Either 'approved' or 'blocked'")
    reasoning: str = Field(description="A brief explanation for the final score and status")
    feedback_points: List[FeedbackPoint] = Field(description="List of specific things to improve")
