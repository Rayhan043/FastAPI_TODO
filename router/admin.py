from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from fastapi import APIRouter
from models import Users, Todos
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated
from database import SessionLocal
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from datetime import timedelta, datetime, timezone 
from router.auth import get_current_user


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db   #database nea kaj korar por jatea ses of kora jai ai jonno for security
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]



 #for Read all the database just(read)
@router.get('/admin/todo')
def read_all(user: user_dependency, db: db_dependency):
  
  if user is None or user.get('role') != 'admin':
    raise HTTPException(status_code=401, detail='Authentication Failed')


  
  return db.query(Todos).all()




#Delect somthing(Delete)
@router.delete('/admin/delete/{todos_id}')
def delete_todos_by_admin(user: user_dependency, db: db_dependency, todos_id: int):
  
  if user is None or user.get('role') != 'admin':
    raise HTTPException(status_code=401, detail='Authentication Failed')

  todo = (db.query(Todos).filter(Todos.id == todos_id).first())

  if todo is None:
    raise HTTPException(status_code=404, detail='Todo not found')

  db.query(Todos).filter(Todos.id == todos_id).delete()

  db.commit()
  return JSONResponse(
      status_code=200, content={'message': 'Todo deleted successfully'})