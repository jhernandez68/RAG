from src.database import Base
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

class IngestedDocument(Base):
    """sql model for ingested_document

    Args:
        Base (_type_): _description_
    """
    __tablename__ = "ingested_documents"
    
    id : Mapped[int] = mapped_column(primary_key=True, index=True)
    file_name : Mapped[str] = mapped_column(unique=True, index=True, nullable=False)
    chunks : Mapped[int] = mapped_column(nullable=False)
    created_at : Mapped[str] = mapped_column(nullable=False)