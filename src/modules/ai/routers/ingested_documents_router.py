from fastapi import APIRouter, Depends
from src.types import APIGetResponseType, APIResponseType, APIGetOneResponseType
from src.modules.ai.schemas.ingested_document import IngestedDocumentCreate,IngestedDocument
from src.database import SessionLocal
from src.modules.ai.database.crud import ingested_documents as ingested_documents_crud
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/ingested_documents",
    tags=["ai -> ingested_documents"]
)

def convert_models_to_schemas(output,schema):
    return [schema.model_validate(i) for i in output]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=APIGetResponseType[IngestedDocument])
async def get_ingested_documents(db:Session=Depends(get_db)) -> APIGetResponseType[IngestedDocument]:
    """Get many of ingested_document

    Returns:
        APIGetResponseType[IngestedDocument]: Response for the api
    """
    
    result= ingested_documents_crud.get_ingested_documents(db)    
    data = convert_models_to_schemas(result,IngestedDocument) 
    response = APIGetResponseType[IngestedDocument](ok="ingested_documents retrieved succesfully",items=data)
    return response

@router.get("/{ingested_document_id}", response_model=APIGetOneResponseType[IngestedDocument])
async def get_one_ingested_document(ingested_document_id:int, db:Session=Depends(get_db)) -> APIGetOneResponseType[IngestedDocument]:
    """Get One result for ingested_document

    Args:
       ingested_document_id (int): id for the ingested_document to query
    
    Returns:
        APIGetOneResponseType[IngestedDocument]: Response for the API.
    """
    
    data = IngestedDocument.model_validate(ingested_documents_crud.get_one_ingested_document(db,ingested_document_id))
    response = APIGetOneResponseType[IngestedDocument](ok=" retrieved succesfully",item=data)
    return response

@router.post("/", response_model=APIResponseType[str])
async def post_ingested_documents(item:IngestedDocumentCreate, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Create one of ingested_document

    Args:
        item (IngestedDocument): ingested_document to be created

    Returns:
        APIResponseType[IngestedDocument]: Response for the api
    """
    ingested_documents_crud.create_ingested_document(db,item)
    response= APIResponseType[str](ok=True,message=" created successfully")
    return response

@router.put("/{ingested_document_id}", response_model=APIResponseType[str])
async def put_ingested_documents(ingested_document_id:int, item:IngestedDocumentCreate, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Update one of ingested_document

    Args:
        ingested_document_id (int): id for the ingested_document to query
        item (IngestedDocument): the body of the ingested_document to be updated

    Returns:
        APIResponseType[str]: Response for the api
    """
    ingested_documents_crud.update_ingested_document(db, ingested_document_id, item)
    response = APIResponseType[str](ok=True, message=" updated successfully")
    return response

@router.delete("/{ingested_document_id}", response_model=APIResponseType[str])
async def delete_ingested_documents(ingested_document_id:int, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Delete one of ingested_document

    Args:
       ingested_document_id (int): id for the ingested_document to query

    Returns:
        APIResponseType[str]: Response for the api
    """
    ingested_documents_crud.delete_ingested_document(db, ingested_document_id)
    response = APIResponseType[str](ok=True, message=" deleted successfully")
    return response