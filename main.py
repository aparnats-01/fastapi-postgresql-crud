from fastapi import FastAPI,HTTPException,Depends
from sqlalchemy.orm import Session
from database import engine,SessionLocal,Base
from schemas import UserCreate,UserResponse
from models import User

app=FastAPI()
Base.metadata.create_all(bind=engine)

def get_db():
    db=SessionLocal()

    try:
        yield db

    finally:
        db.close()


@app.post("/users",response_model=UserResponse)
def create_user(user:UserCreate,db:Session=Depends(get_db)):
    new_user=User(
        name=user.name,
        email=user.email,
        age=user.age
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.get("/users/{user_id}",response_model=UserResponse)
def ger_user_by_id(user_id:int,db:Session=Depends(get_db)):
    user = db.query(User).filter(User.id==user_id).first()
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="user not found"
        )
    return user
@app.get("/user",response_model=list[UserResponse])
def get_user(db:Session=Depends(get_db)):
    user = db.query(User).all()
    return user

@app.put("/users/{user_id}",response_model=UserResponse)
def update_user(user_id:int,user_data:UserCreate,db:Session=Depends(get_db)):
    user= db.query(User).filter(User.id==user_id).first()
    if user is None:
            raise HTTPException(
                status_code=404,
                detail="user not found"
            )
    user.name=user_data.name
    user.emal=user_data.email
    user.age=user_data.age

    db.commit()
    db.refresh(user)
    return user

@app.delete("/users/{user_id}")
def delete_user(user_id:int, db:Session=Depends(get_db)):

    # Find user
    user = db.query(User).filter(User.id == user_id).first()


    # Check user exists
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )


    # Delete user
    db.delete(user)


    # Save changes
    db.commit()


    return {
        "message": "User deleted successfully"
    }