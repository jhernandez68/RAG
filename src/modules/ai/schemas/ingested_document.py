from pydantic import BaseModel        

class IngestedDocumentBase(BaseModel):
    file_name: str
    chunks: int
    created_at: str

class IngestedDocumentCreate(IngestedDocumentBase):
    pass

class IngestedDocument(IngestedDocumentBase):
    id: int
    class Config:
        from_attributes = True