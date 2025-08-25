from sqlalchemy.orm import Session

from src.modules.ai.database.models import question_log_sql_model
from src.modules.ai.schemas import question_log
sql_model= question_log_sql_model.QuestionLog
create_model_schema = question_log.QuestionLogCreate

def get_one_question_log(db: Session, question_log_id: int):
    return db.query(sql_model).filter(sql_model.id == question_log_id).first()

def get_question_logs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(sql_model).offset(skip).limit(limit).all()

def create_question_log(db: Session, question_log: create_model_schema):
    db_question_log = sql_model(**question_log.model_dump())
    db.add(db_question_log)
    db.commit()
    db.refresh(db_question_log)
    return db_question_log

def update_question_log(db: Session, question_log_id: int, question_log: create_model_schema):
    db_question_log = db.query(sql_model).filter(sql_model.id == question_log_id).first()
    if db_question_log is None:
        return None
    updated_data = question_log.model_dump()
    for key, value in updated_data.items():
        setattr(db_question_log, key, value)
    db.commit()
    db.refresh(db_question_log)
    return db_question_log

def delete_question_log(db: Session, question_log_id: int):
    db_question_log = db.query(sql_model).filter(sql_model.id == question_log_id).first()
    if db_question_log is None:
        return None
    db.delete(db_question_log)
    db.commit()
    return db_question_log