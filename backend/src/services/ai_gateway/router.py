from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.services.ai_gateway import service

router = APIRouter(prefix="/api/ai", tags=["AI Gateway"])


class ClassifyRequest(BaseModel):
    description: str = Field(..., min_length=10)


class ClassifyResponse(BaseModel):
    category: str
    solution: str


class GenerateExerciseRequest(BaseModel):
    theory: str
    difficulty: str = "medium"


class VerifySolutionRequest(BaseModel):
    exercise: str
    user_solution: str


@router.post("/classify", response_model=ClassifyResponse)
async def classify_task(data: ClassifyRequest):
    try:
        category, solution = await service.classify_and_solve(data.description)
        return ClassifyResponse(category=category, solution=solution)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-exercise")
async def generate_exercise(data: GenerateExerciseRequest):
    try:
        exercise = await service.generate_exercise(data.theory, data.difficulty)
        return {"exercise": exercise}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify-solution")
async def verify_solution(data: VerifySolutionRequest):
    try:
        result = await service.verify_solution(data.exercise, data.user_solution)
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    