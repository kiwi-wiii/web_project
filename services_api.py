from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# Подключение к той же SQLite БД
SQLALCHEMY_DATABASE_URL = "sqlite:///./salon.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# SQLAlchemy-модель для таблицы services в БД
class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, nullable=False)
    title = Column(String(100), nullable=False)
    desc = Column(String(100), nullable=False)
    duration = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)


# Создаём таблицу services, если её ещё нет в salon.db
Base.metadata.create_all(bind=engine)


# Задание 1. Pydantic-модель ServiceCreate с ограничениями
class ServiceCreate(BaseModel):
    categoryId: int
    title: str = Field(..., min_length=1, max_length=100)
    desc: str = Field(..., min_length=1, max_length=100)
    duration: int = Field(..., ge=30, le=180)  # от 30 минут до 3 часов (180 мин)
    price: float = Field(..., gt=0)            # строго больше 0

    @field_validator("title", "desc")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Поле не может быть пустым или состоять только из пробелов")
        return value


app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Задание 2. Реализация POST /services (возвращает код 201)
@app.post("/services", status_code=status.HTTP_201_CREATED)
def create_service(service_data: ServiceCreate, db: Session = Depends(get_db)):
    # Проверяем, что указана существующая категория (1..4 из предыдущего задания)
    valid_categories = {1, 2, 3, 4}
    if service_data.categoryId not in valid_categories:
        raise HTTPException(status_code=404, detail="Category not found")

    new_service = Service(
        category_id=service_data.categoryId,
        title=service_data.title,
        desc=service_data.desc,
        duration=service_data.duration,
        price=service_data.price,
    )
    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    return {
        "id": new_service.id,
        "categoryId": new_service.category_id,
        "title": new_service.title,
        "desc": new_service.desc,
        "duration": new_service.duration,
        "price": new_service.price,
    }
