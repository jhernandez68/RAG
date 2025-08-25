from src.database import Base
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

class QuestionLog(Base):
    """sql model for question_log

    Args:
        Base (_type_): _description_
    """
    __tablename__ = "question_logs"
    
    id : Mapped[int] = mapped_column(primary_key=True, index=True)
    question : Mapped[str] = mapped_column(nullable=False)
    answer : Mapped[str] = mapped_column(nullable=False)
    latency_ms : Mapped[float] = mapped_column(nullable=False)
    created_at : Mapped[str] = mapped_column(nullable=False)