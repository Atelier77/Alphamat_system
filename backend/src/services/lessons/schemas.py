from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional


class CourseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    category: str = Field(..., min_length=3, max_length=100)


class LessonBriefOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    order_index: int


class TopicOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    order_index: int
    lessons: list[LessonBriefOut] = []


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: Optional[str] = None
    category: str
    created_at: datetime
    topics: list[TopicOut] = []


class TopicCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(..., min_length=5, max_length=200)
    order_index: int = 0


class LessonCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(..., min_length=5, max_length=200)
    theory: str = Field(..., min_length=50)
    order_index: int = 0


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    theory: str
    topic_id: UUID
    order_index: int
    created_at: datetime


class LessonProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    lesson_id: UUID
    is_completed: bool
    completed_at: Optional[datetime] = None


class ExerciseRequest(BaseModel):
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$")


class ExerciseResponse(BaseModel):
    exercise: str
    lesson_id: str


class VerifySolutionRequest(BaseModel):
    exercise: str
    user_solution: str


class VerifySolutionResponse(BaseModel):
    is_correct: bool
    feedback: str
    
class CompleteLessonResponse(BaseModel):
    progress: LessonProgressOut
    granted_achievements: list[dict] = []
