from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class ShortURL(Base):
    __tablename__ = "urls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    short_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    full_url: Mapped[str] = mapped_column(String, nullable=False)
