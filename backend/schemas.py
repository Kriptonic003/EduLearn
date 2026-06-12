from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from datetime import datetime, date

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class TrackResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    model_config = ConfigDict(from_attributes=True)

class LessonResponse(BaseModel):
    id: int
    module_id: int
    name: str
    content: str
    order_index: int
    is_completed: bool = False
    is_unlocked: bool = False
    model_config = ConfigDict(from_attributes=True)

class QuizQuestion(BaseModel):
    id: int
    question: str
    options: List[str]
    # correct option index not sent to client directly to prevent cheating, verified in backend

class QuizResponse(BaseModel):
    id: int
    module_id: int
    questions: List[QuizQuestion]
    model_config = ConfigDict(from_attributes=True)

class ModuleResponse(BaseModel):
    id: int
    track_id: int
    name: str
    order_index: int
    is_completed: bool = False
    is_unlocked: bool = False
    lessons: List[LessonResponse] = []
    has_quiz: bool = False
    model_config = ConfigDict(from_attributes=True)

class UserTrackSelect(BaseModel):
    user_id: int
    track_id: int

class LessonCompleteRequest(BaseModel):
    user_id: int
    lesson_id: int

class QuizAnswerSubmission(BaseModel):
    question_id: int
    selected_option_index: int

class QuizSubmitRequest(BaseModel):
    user_id: int
    module_id: int
    answers: List[QuizAnswerSubmission]

class QuizSubmitResponse(BaseModel):
    passed: bool
    score: int
    total_questions: int
    next_lesson_id: Optional[int] = None
    next_module_id: Optional[int] = None
    message: str

class DashboardProgressResponse(BaseModel):
    completion_percentage: float
    streak: int
    next_lesson: Optional[LessonResponse] = None
    unlocked_modules_count: int
    total_modules_count: int
    active_track: Optional[TrackResponse] = None
    model_config = ConfigDict(from_attributes=True)
