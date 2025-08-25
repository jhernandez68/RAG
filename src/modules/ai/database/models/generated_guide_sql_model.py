from src.database import Base
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

class GeneratedGuide(Base):
    """sql model for generated_guide

    Args:
        Base (_type_): _description_
    """
    __tablename__ = "generated_guides"
    
    id : Mapped[int] = mapped_column(primary_key=True, index=True)
    concepts : Mapped[str] = mapped_column(nullable=False)
    content : Mapped[str] = mapped_column(nullable=False)
    created_at : Mapped[str] = mapped_column(nullable=False)