from fastapi import APIRouter, Depends
from src.types import APIGetResponseType, APIResponseType, APIGetOneResponseType
from src.modules.ai.schemas.question_log import QuestionLogCreate,QuestionLog
from src.database import SessionLocal
from src.modules.ai.database.crud import question_logs as question_logs_crud
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/question_logs",
    tags=["ai -> question_logs"]
)

def convert_models_to_schemas(output,schema):
    return [schema.model_validate(i) for i in output]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=APIGetResponseType[QuestionLog])
async def get_question_logs(db:Session=Depends(get_db)) -> APIGetResponseType[QuestionLog]:
    """Get many of question_log

    Returns:
        APIGetResponseType[QuestionLog]: Response for the api
    """
    
    result= question_logs_crud.get_question_logs(db)    
    data = convert_models_to_schemas(result,QuestionLog) 
    response = APIGetResponseType[QuestionLog](ok="question_logs retrieved succesfully",items=data)
    return response

@router.get("/{question_log_id}", response_model=APIGetOneResponseType[QuestionLog])
async def get_one_question_log(question_log_id:int, db:Session=Depends(get_db)) -> APIGetOneResponseType[QuestionLog]:
    """Get One result for question_log

    Args:
       question_log_id (int): id for the question_log to query
    
    Returns:
        APIGetOneResponseType[QuestionLog]: Response for the API.
    """
    
    data = QuestionLog.model_validate(question_logs_crud.get_one_question_log(db,question_log_id))
    response = APIGetOneResponseType[QuestionLog](ok=" retrieved succesfully",item=data)
    return response

@router.post("/", response_model=APIResponseType[str])
async def post_question_logs(item:QuestionLogCreate, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Create one of question_log

    Args:
        item (QuestionLog): question_log to be created

    Returns:
        APIResponseType[QuestionLog]: Response for the api
    """
    question_logs_crud.create_question_log(db,item)
    response= APIResponseType[str](ok=True,message=" created successfully")
    return response

@router.put("/{question_log_id}", response_model=APIResponseType[str])
async def put_question_logs(question_log_id:int, item:QuestionLogCreate, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Update one of question_log

    Args:
        question_log_id (int): id for the question_log to query
        item (QuestionLog): the body of the question_log to be updated

    Returns:
        APIResponseType[str]: Response for the api
    """
    question_logs_crud.update_question_log(db, question_log_id, item)
    response = APIResponseType[str](ok=True, message=" updated successfully")
    return response

@router.delete("/{question_log_id}", response_model=APIResponseType[str])
async def delete_question_logs(question_log_id:int, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Delete one of question_log

    Args:
       question_log_id (int): id for the question_log to query

    Returns:
        APIResponseType[str]: Response for the api
    """
    question_logs_crud.delete_question_log(db, question_log_id)
    response = APIResponseType[str](ok=True, message=" deleted successfully")
    return response