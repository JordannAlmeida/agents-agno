from fastapi import APIRouter
from fastapi import Depends
from fastapi import Response
from app.api.v1.schemes.agents import ReviewArchitectureRequest
from app.core.agents.workflow_architecture_reveiw import TeamsAgentsReviewArchitectureReview

def get_team_review_architecture():
    team = TeamsAgentsReviewArchitectureReview()
    try:
        return team
    finally:
        pass

router = APIRouter()

@router.post(path="/ai/review-architecture")
async def review_architecture(user_input: ReviewArchitectureRequest, team: TeamsAgentsReviewArchitectureReview = Depends(get_team_review_architecture)):
    """
    Endpoint to review software architecture based on user input.
    """
    review = await team.review_architecture(user_input.input)
    review_fixed = await team.review_response(review)

    return Response(content=review_fixed, media_type="text/markdown")