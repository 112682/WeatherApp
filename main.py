from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from fastapi_app import models, schemas, database

app = FastAPI(title="Weather App API with Login and Cities")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


models.Base.metadata.create_all(bind=database.engine)

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


@app.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed = get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/login", response_model=schemas.UserOut)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    return db_user


@app.post("/cities", response_model=schemas.CityOut)
def add_city(city_in: schemas.CityCreate, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(models.User.id == city_in.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db_city = models.City(name=city_in.name, user_id=city_in.user_id)
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city

@app.get("/users/{user_id}/cities", response_model=list[schemas.CityOut])
def list_cities(user_id: int, db: Session = Depends(get_db)):
    cities = db.query(models.City).filter(models.City.user_id == user_id).all()
    return cities

@app.delete("/cities/{city_id}")
def delete_city(city_id: int, db: Session = Depends(get_db)):
    city = db.query(models.City).filter(models.City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    db.delete(city)
    db.commit()
    return {"detail": "City deleted"}
