from sqlalchemy.orm import Session

from src.modules.ai.database.models import ingested_document_sql_model
from src.modules.ai.schemas import ingested_document
sql_model= ingested_document_sql_model.IngestedDocument
create_model_schema = ingested_document.IngestedDocumentCreate

def get_one_ingested_document(db: Session, ingested_document_id: int):
    return db.query(sql_model).filter(sql_model.id == ingested_document_id).first()

def get_ingested_documents(db: Session, skip: int = 0, limit: int = 100):
    return db.query(sql_model).offset(skip).limit(limit).all()

def create_ingested_document(db: Session, ingested_document: create_model_schema):
    db_ingested_document = sql_model(**ingested_document.model_dump())
    db.add(db_ingested_document)
    db.commit()
    db.refresh(db_ingested_document)
    return db_ingested_document

def update_ingested_document(db: Session, ingested_document_id: int, ingested_document: create_model_schema):
    db_ingested_document = db.query(sql_model).filter(sql_model.id == ingested_document_id).first()
    if db_ingested_document is None:
        return None
    updated_data = ingested_document.model_dump()
    for key, value in updated_data.items():
        setattr(db_ingested_document, key, value)
    db.commit()
    db.refresh(db_ingested_document)
    return db_ingested_document

def delete_ingested_document(db: Session, ingested_document_id: int):
    db_ingested_document = db.query(sql_model).filter(sql_model.id == ingested_document_id).first()
    if db_ingested_document is None:
        return None
    db.delete(db_ingested_document)
    db.commit()
    return db_ingested_document