from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# Подключение к SQLite БД
SQLALCHEMY_DATABASE_URL = "sqlite:///./salon.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Задание 1. Модель Master и таблица masters
class Master(Base):
    __tablename__ = "masters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    specialization = Column(String, nullable=False)


# Создание таблицы в БД
Base.metadata.create_all(bind=engine)


# Первичное наполнение таблицы masters тестовыми данными
def init_db():
    db = SessionLocal()
    try:
        if db.query(Master).count() == 0:
            db.add_all([
                Master(id=1, name="Анна", specialization="Парикмахер"),
                Master(id=2, name="Мария", specialization="Визажист"),
            ])
            db.commit()
    finally:
        db.close()


init_db()

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Задание 2. API-методы

# GET /masters и GET /masters?specialization=Парикмахер
@app.get("/masters")
def get_masters(specialization: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Master)
    if specialization:
        query = query.filter(Master.specialization == specialization)
    return query.all()


# GET /masters/{master_id}
@app.get("/masters/{master_id}")
def get_master_by_id(master_id: int, db: Session = Depends(get_db)):
    master = db.query(Master).filter(Master.id == master_id).first()
    if master is None:
        raise HTTPException(status_code=404, detail="Master not found")
    return master
