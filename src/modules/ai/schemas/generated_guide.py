from pydantic import BaseModel        

class GeneratedGuideBase(BaseModel):
    concepts: str
    content: str
    created_at: str

class GeneratedGuideCreate(GeneratedGuideBase):
    pass

class GeneratedGuide(GeneratedGuideBase):
    id: int
    class Config:
        from_attributes = True