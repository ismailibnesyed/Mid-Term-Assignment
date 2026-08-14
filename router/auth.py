from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import timedelta, datetime, timezone
from typing import Annotated
from database import SessionLocal
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt


router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

# Password hashing 
bcrypt_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# Use OAuth2 bearer tokens for login
OAuth2_bearer = OAuth2PasswordBearer(
    tokenUrl='auth/login'
)

# JWT tokens
SECRET_KEY = '1107c977dd07554fa55dcf709a03d2ce03251ed33b651d63f66fc0515b5e683e'
ALGORITHM = 'HS256'


# =========================
# Pydantic Model
# =========================

class RegisterUser(BaseModel):
    email: str
    username: str
    password: str



# =========================
# Authenticate User
# =========================

def authenticate_user(username, password, db):
    user = db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False
    if bcrypt_context.verify(password, user.hashed_password):
        return user
    return False


# =========================
# Create JWT Access Token
# =========================

def create_access_token(username: str, user_id: int, expires_delta: timedelta):
    encode = {'sub' : username, 'id' : user_id}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(
        encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# =========================
# Decode Token
# =========================

def get_current_user(token: Annotated[str, Depends(OAuth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: int = payload.get('id')

        if username is None or user_id is None:
            raise HTTPException(status_code=404, detail='Username and user id is not match.')
        return {'Username': username, 'id': user_id}
    except:
        raise HTTPException(status_code=404, detail='Invalid, User Not found.')



# =========================
# Database Dependency
# =========================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

# =========================
# Register User
# =========================

@router.post("/register")
def register_user(
    db: db_dependency,
    new_user: RegisterUser
):
    existing_user = db.query(Users).filter(
        (Users.username == new_user.username) | (Users.email == new_user.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="A user with this username or email already exists."
        )

    user_model = Users(
        email=new_user.email,
        username=new_user.username,
        hashed_password=bcrypt_context.hash(new_user.password)
    )

    db.add(user_model)
    db.commit()
    db.refresh(user_model)

    return JSONResponse(
        status_code=201,
        content={
            "message": "User registered successfully."
        }
    )


# =========================
# Login User
# =========================

@router.post("/login")
def login_user(db: db_dependency, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=404, detail='Failed Authentication.')

    token = create_access_token(user.username, user.id, timedelta(minutes=30))
    return {
    "access_token": token,
    "token_type": "bearer"
    }
