from pydantic import BaseModel        

class QuestionLogBase(BaseModel):
    question: str
    answer: str
    latency_ms: float
    created_at: str

class QuestionLogCreate(QuestionLogBase):
    pass

class QuestionLog(QuestionLogBase):
    id: int
    class Config:
        from_attributes = True