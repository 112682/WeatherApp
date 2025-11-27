from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from . import models, schemas, database

router = APIRouter(prefix="/auth", tags=["Auth"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):

    #existing = db.query(models.User).filter(models.User.username == user.username).first()
   # if existing:
        #raise HTTPException(status_code=400, detail="Username već postoji")

    #hashed_pw = pwd_context.hash(user.password)
   # new_user = models.User(username=user.username, hashed_password=hashed_pw)

    uname = user.username.strip().lower

    existing = db.query(models.User).filter(models.User.username == uname).first()
    print("existing =", existing)


    if existing:
        raise HTTPException(status_code=400, detail="Username već postoji")

    hashed_pw = pwd_context.hash(user.password)
    new_user = models.User(username=uname, hashed_password=hashed_pw)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user



@router.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    print("existing =", db_user)


    if not db_user or not pwd_context.verify(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Pogrešan username ili password")

    return {"message": "Login uspješan", "user_id": db_user.id}
