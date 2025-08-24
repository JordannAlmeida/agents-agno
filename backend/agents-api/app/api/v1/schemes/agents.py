from pydantic import BaseModel

class ReviewArchitectureResponse(BaseModel):
    review: str

class ReviewArchitectureRequest(BaseModel):
    input: str