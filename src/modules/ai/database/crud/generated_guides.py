from sqlalchemy.orm import Session

from src.modules.ai.database.models import generated_guide_sql_model
from src.modules.ai.schemas import generated_guide
sql_model= generated_guide_sql_model.GeneratedGuide
create_model_schema = generated_guide.GeneratedGuideCreate

def get_one_generated_guide(db: Session, generated_guide_id: int):
    return db.query(sql_model).filter(sql_model.id == generated_guide_id).first()

def get_generated_guides(db: Session, skip: int = 0, limit: int = 100):
    return db.query(sql_model).offset(skip).limit(limit).all()

def create_generated_guide(db: Session, generated_guide: create_model_schema):
    db_generated_guide = sql_model(**generated_guide.model_dump())
    db.add(db_generated_guide)
    db.commit()
    db.refresh(db_generated_guide)
    return db_generated_guide

def update_generated_guide(db: Session, generated_guide_id: int, generated_guide: create_model_schema):
    db_generated_guide = db.query(sql_model).filter(sql_model.id == generated_guide_id).first()
    if db_generated_guide is None:
        return None
    updated_data = generated_guide.model_dump()
    for key, value in updated_data.items():
        setattr(db_generated_guide, key, value)
    db.commit()
    db.refresh(db_generated_guide)
    return db_generated_guide

def delete_generated_guide(db: Session, generated_guide_id: int):
    db_generated_guide = db.query(sql_model).filter(sql_model.id == generated_guide_id).first()
    if db_generated_guide is None:
        return None
    db.delete(db_generated_guide)
    db.commit()
    return db_generated_guide