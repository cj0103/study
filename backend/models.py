from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class QuestionGenerate(BaseModel):
    subject: str = Field(..., description="科目")
    grade: str = Field(..., description="年级")
    question_type: Literal["填空题", "选择题", "应用题"] = Field(..., description="题型")
    knowledge_point: Optional[str] = Field(None, description="知识点")
    difficulty: Optional[str] = Field("medium", description="难度")

class Question(BaseModel):
    id: str
    question_type: str
    question: str
    options: Optional[List[str]] = None
    answer: str
    explanation: str
    difficulty: str
    source_wrong_id: Optional[str] = None

class AnswerSubmit(BaseModel):
    question_id: str
    user_answer: str

class AnswerResult(BaseModel):
    is_correct: bool
    correct_answer: str
    explanation: str
    audio_url: Optional[str] = None
    unit_warning: Optional[str] = None

class GenerateResponse(BaseModel):
    questions: List[Question]
    source: Optional[str] = None
    message: Optional[str] = None
