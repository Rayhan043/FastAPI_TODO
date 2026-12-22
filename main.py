from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
import models
from models import Todos, Users
from typing import Annotated
from database import engine, SessionLocal
from fastapi.responses import JSONResponse
from typing import Optional
from router import auth, admin
from router.auth import get_current_user

app = FastAPI()

#For create make Pydantic basemodel and OBJ
class Todo(BaseModel):
        id : int
        title : str
        description : str = Field(max_length=100)
        priority : int = Field(gt=0, lt=6)
        completed : bool


class Todoupdate(BaseModel): #For edit spechific kichu 
        # id : Optional[int]
        title : Optional[str] = Field(default=None)
        description : Optional[str] = Field(default=None, max_length=100)
        priority : Optional[int] = Field(default=None,gt=0, lt=6)
        completed : Optional[bool] = Field(default=None)



models.Base.metadata.create_all(bind=engine)#database connect
app.include_router(auth.router) #Authentication connect 
app.include_router(admin.router)



def get_db():
    db = SessionLocal()
    try:
        yield db   #database nea kaj korar por jatea ses of kora jai ai jonno for security
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


 #for Read all the database just(read)
@app.get('/')
def read_todos(user: user_dependency, db: db_dependency):
  if user is None:
    raise HTTPException(status_code=401, detail='Authentication Failed')
  return db.query(Todos).filter(Todos.owner_id == user.get('id')).all()



#show specific data(read)
@app.get('/specific/{todo_id}')
def Show_single(user: user_dependency,db: db_dependency, todo_id:int):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    specific_todo = db.query(Todos).filter(Todos.owner_id == user.get('id')).filter(Todos.id ==todo_id).first()

    if specific_todo is not None:
        return specific_todo
    else:
        raise HTTPException(status_code=404, detail='Data Not Found')


#akhon data making or creating on the dataBase(create)
@app.post('/create/')
def create_todos(user: user_dependency, db: db_dependency, new_todo : Todo):

     if user is None:
         raise HTTPException(status_code=401, detail='Failed Authentication')
     todo_model = Todos(**new_todo.model_dump(), owner_id = user.get('id'))
     db.add(todo_model)
     db.commit()

     return JSONResponse(status_code=201, content={'message': 'Data added Successfully'})



#Update the data(update)
@app.put("/edit/{todo_id}")
def update_todos(user: user_dependency,db: db_dependency, todo_id: int, update_todo: Todoupdate):
  if user is None:
      raise HTTPException(status_code=401, details='Failed Authintation')
  todo = db.query(Todos).filter(Todos.owner_id == user.get('id')).filter(Todos.id == todo_id).first()
  if todo is None:
    raise HTTPException(status_code=404, detail="To do not found")

  update_data = update_todo.model_dump(exclude_unset=True)

  for key, value in update_data.items():
    setattr(todo, key, value)

  db.commit()
  db.refresh(todo)
  return JSONResponse(
      status_code=200, content={"message": "To do updated successfully"}
  )



#Delect somthing(Delete)

@app.delete('/delete/{todos_id}')
def delete_todos(user: user_dependency, db: db_dependency, todos_id: int):
  
  if user is None:
    raise HTTPException(status_code=401, detail='Authentication Failed')

  todo = (db.query(Todos).filter(Todos.id == todos_id).filter(Todos.owner_id == user.get('id')).first())

  if todo is None:
    raise HTTPException(status_code=404, detail='Todo not found')

  db.query(Todos).filter(Todos.id == todos_id).filter(Todos.owner_id == user.get('id')).delete()

  db.commit()
  return JSONResponse(
      status_code=200, content={'message': 'Todo deleted successfully'}
  )



#view user
@app.get('/user')
def read_todos(user: user_dependency, db: db_dependency):
  if user is None:
    raise HTTPException(status_code=401, detail='Authentication Failed')
  return db.query(Users).filter(Users.id == user.get('id')).first()