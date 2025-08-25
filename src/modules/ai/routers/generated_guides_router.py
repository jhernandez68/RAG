from fastapi import APIRouter, Depends
from src.types import APIGetResponseType, APIResponseType, APIGetOneResponseType
from src.modules.ai.schemas.generated_guide import GeneratedGuideCreate,GeneratedGuide
from src.database import SessionLocal
from src.modules.ai.database.crud import generated_guides as generated_guides_crud
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/generated_guides",
    tags=["ai -> generated_guides"]
)

def convert_models_to_schemas(output,schema):
    return [schema.model_validate(i) for i in output]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=APIGetResponseType[GeneratedGuide])
async def get_generated_guides(db:Session=Depends(get_db)) -> APIGetResponseType[GeneratedGuide]:
    """Get many of generated_guide

    Returns:
        APIGetResponseType[GeneratedGuide]: Response for the api
    """
    
    result= generated_guides_crud.get_generated_guides(db)    
    data = convert_models_to_schemas(result,GeneratedGuide) 
    response = APIGetResponseType[GeneratedGuide](ok="generated_guides retrieved succesfully",items=data)
    return response

@router.get("/{generated_guide_id}", response_model=APIGetOneResponseType[GeneratedGuide])
async def get_one_generated_guide(generated_guide_id:int, db:Session=Depends(get_db)) -> APIGetOneResponseType[GeneratedGuide]:
    """Get One result for generated_guide

    Args:
       generated_guide_id (int): id for the generated_guide to query
    
    Returns:
        APIGetOneResponseType[GeneratedGuide]: Response for the API.
    """
    
    data = GeneratedGuide.model_validate(generated_guides_crud.get_one_generated_guide(db,generated_guide_id))
    response = APIGetOneResponseType[GeneratedGuide](ok=" retrieved succesfully",item=data)
    return response

@router.post("/", response_model=APIResponseType[str])
async def post_generated_guides(item:GeneratedGuideCreate, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Create one of generated_guide

    Args:
        item (GeneratedGuide): generated_guide to be created

    Returns:
        APIResponseType[GeneratedGuide]: Response for the api
    """
    generated_guides_crud.create_generated_guide(db,item)
    response= APIResponseType[str](ok=True,message=" created successfully")
    return response

@router.put("/{generated_guide_id}", response_model=APIResponseType[str])
async def put_generated_guides(generated_guide_id:int, item:GeneratedGuideCreate, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Update one of generated_guide

    Args:
        generated_guide_id (int): id for the generated_guide to query
        item (GeneratedGuide): the body of the generated_guide to be updated

    Returns:
        APIResponseType[str]: Response for the api
    """
    generated_guides_crud.update_generated_guide(db, generated_guide_id, item)
    response = APIResponseType[str](ok=True, message=" updated successfully")
    return response

@router.delete("/{generated_guide_id}", response_model=APIResponseType[str])
async def delete_generated_guides(generated_guide_id:int, db:Session=Depends(get_db)) -> APIResponseType[str]:
    """Delete one of generated_guide

    Args:
       generated_guide_id (int): id for the generated_guide to query

    Returns:
        APIResponseType[str]: Response for the api
    """
    generated_guides_crud.delete_generated_guide(db, generated_guide_id)
    response = APIResponseType[str](ok=True, message=" deleted successfully")
    return response