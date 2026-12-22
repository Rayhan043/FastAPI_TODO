from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel,Field
from fastapi import APIRouter
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated, Optional
from database import SessionLocal
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from datetime import timedelta, datetime, timezone





router = APIRouter()

bcrypt_contex = CryptContext(schemes=['bcrypt'], deprecated='auto') #password hash korar jonno
OAuth2_bearer = OAuth2PasswordBearer(tokenUrl='login')

SECRET_KEY = 'a97a113b8a469575e1239262988f0b429845df1974d79fc6b4200bfffd0d999b' #ai code dea neya, openssl rand -hex 32

ALGORITHM = 'HS256'


#For create make Pydantic basemodel and OBJ
class CreateUsers(BaseModel):
     email : str
     username : str
     firstname : str
     lastname : str
     password : str
     role : str
     phon_number : str


class updateuser(BaseModel): #For edit spechific kichu 
        email : Optional[str] = Field(default=None)
        username : Optional[str] = Field(default=None, max_length=100)
        firstname : Optional[str] = Field(default=None, max_length=100)
        lastname : Optional[str] = Field(default=None, max_length=100)
        phon_number : Optional[str] = Field(default=None, max_length=20)


class updatepassword(BaseModel): 
    current_password : str
    new_password : str

def authenticate_user(username, password, db): #password matching korar jonno use 
    user = db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False

    if bcrypt_contex.verify(password, user.hash_password):
        return user
    return False


def create_access_token(username: str, user_id:int, expires_delta: timedelta):
    encode = {'sub': username, 'id': user_id}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)



# Decode token
def get_current_user(token: Annotated[str, Depends(OAuth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')

        if username is None or user_id is None:
            raise HTTPException(status_code=401, detail='Could not validate user')

        return {'username': username, 'id': user_id}
    except:
        raise HTTPException(status_code=401, detail='Could not validate user')



def get_db():
    db = SessionLocal()
    try:
        yield db   #database nea kaj korar por jatea ses of kora jai ai jonno for security
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]



@router.post("/createuser")
def create_users(db: db_dependency, new_user: CreateUsers):
  User_model = Users(
      email=new_user.email,
      username=new_user.username,
      firstname=new_user.firstname,
      lastname=new_user.lastname,
      hash_password=bcrypt_contex.hash(new_user.password),  # hash korar jonno
      is_active=True,
      role=new_user.role,
      phon_number=new_user.phon_number
  )
  db.add(User_model)
  db.commit()
  return JSONResponse(status_code=201, content={"message": "User added Successfully"})



#Login verfication
@router.post('/login')
def login_user(db : db_dependency, from_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(from_data.username, from_data.password,db)


    if not user:
        raise HTTPException(status_code=401, details='Failed Authintation')

    token = create_access_token(user.username, user.id, timedelta(minutes=30))
    return {'access_token': token, 'token_type': 'bearer'}


#Edit User
@router.put("/edituser")
def update_user(user: user_dependency,db: db_dependency, update_user: updateuser):
  
  if user is None:
      raise HTTPException(status_code=401, details='Failed Authintation')
  
  user = db.query(Users).filter(Users.id == user.get('id')).first()



  update_data = update_user.model_dump(exclude_unset=True)

  for key, value in update_data.items():
    setattr(user, key, value)

  db.commit()
  db.refresh(user)
  return JSONResponse(
      status_code=200, content={"message": "User updated successfully"}
  )




#change password
@router.put("/passwordchange")
def update_password(user: user_dependency,db: db_dependency, update_password: updatepassword):
  
  if user is None:
      raise HTTPException(status_code=401, details='Failed Authintation')
  
  user = db.query(Users).filter(Users.id == user.get('id')).first()

  if not bcrypt_contex.verify(update_password.current_password, user.hash_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")



  user.hash_password = bcrypt_contex.hash(update_password.new_password)

  db.add(user)

  db.commit()
  db.refresh(user)
  return JSONResponse(
      status_code=200, content={"message": "password updated successfully"}
  )
