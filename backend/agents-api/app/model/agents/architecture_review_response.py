from pydantic import BaseModel, Field

class ArchitectureReviewResponse(BaseModel):
    final_response: str = Field(description="The exacly and just it, complete markdown that represents the final response of summarize.")

