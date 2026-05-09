from pydantic import BaseModel, Field
from typing import List, Optional

class BugFinding(BaseModel):
    line_number: Optional[int] = Field(description="The line number of the bug, if applicable.")
    description: str = Field(description="Clear explanation of the vulnerability or logic flaw.")
    severity: str = Field(description="Must be exactly: CRITICAL, HIGH, MEDIUM, or LOW.")
    suggested_fix: str = Field(description="Code snippet showing how to fix it.")

class BugReport(BaseModel):
    bugs: List[BugFinding] = Field(description="List of bugs found. Empty list if code is perfect.")

class ComplexityReport(BaseModel):
    cyclomatic_complexity_score: int = Field(description="Estimated complexity score (1-10).")
    refactor_suggestions: List[str] = Field(description="Ways to make the code cleaner/DRY.")
    readability_feedback: str = Field(description="Overall verdict on variable naming and structure.")