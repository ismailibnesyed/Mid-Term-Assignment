from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Annotated, Optional, Literal
from datetime import date
from fastapi.responses import JSONResponse

import models
from models import Transactions, Users
from router.auth import get_current_user
from database import engine, SessionLocal
from router import auth


# Create the FastAPI app object
app = FastAPI()


# Make sure database tables are created
models.Base.metadata.create_all(bind=engine)


# Add router from auth module
app.include_router(auth.router)


# =========================
# Pydantic Models
# =========================

# new transaction
class TransactionCreate(BaseModel):
    id: int
    title: str
    amount: float = Field(gt=0)
    type: Literal["income", "expense"]
    category: str
    date: date


# existing transaction
class TransactionUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[Literal["income", "expense"]] = None
    category: Optional[str] = None
    date: Optional[date] = None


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


# =========================
# User Dependency
# =========================

# Get current user from token before handling request
user_dependency = Annotated[dict, Depends(get_current_user)]


# =========================
# GET ALL TRANSACTIONS
# =========================

@app.get("/transactions")
def read_transactions(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication.')
    return db.query(Transactions).filter(Transactions.owner_id == user.get('id')).all()


# =========================
# FILTER TRANSACTIONS
# =========================

@app.get("/transactions/filter")
def filter_transactions(
    user: user_dependency,
    db: db_dependency,
    type: Optional[Literal["income", "expense"]] = None,
    category: Optional[str] = None,
    minimum_amount: Optional[float] = None,
    maximum_amount: Optional[float] = None
):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication.')

    query = db.query(Transactions).filter(Transactions.owner_id == user.get('id'))

    if type is not None:
        query = query.filter(Transactions.type == type)
    if category is not None:
        query = query.filter(Transactions.category == category)
    if minimum_amount is not None:
        query = query.filter(Transactions.amount >= minimum_amount)
    if maximum_amount is not None:
        query = query.filter(Transactions.amount <= maximum_amount)

    return query.all()


# =========================
# GET SPECIFIC TRANSACTION
# =========================

@app.get("/transactions/{transaction_id}")
def read_specific_transaction(user: user_dependency, db: db_dependency, transaction_id: int):
    if user is None:
        raise HTTPException(status_code=404, detail='User Not found. Try again.')

    specific_transaction = (
        db.query(Transactions)
        .filter(Transactions.owner_id == user.get('id'))
        .filter(Transactions.id == transaction_id)
        .first()
    )

    if specific_transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found. Please try again."
        )

    return specific_transaction


# =========================
# CREATE TRANSACTION
# =========================

@app.post("/transactions")
def create_transaction(user: user_dependency, db: db_dependency, new_transaction: TransactionCreate):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication.')
    
    transaction_model = Transactions(**new_transaction.model_dump(), owner_id=user.get('id'))
    db.add(transaction_model)
    db.commit()
    db.refresh(transaction_model)

    return transaction_model


# =========================
# UPDATE TRANSACTION
# =========================

@app.put("/transactions/{transaction_id}")
def update_transaction(
    user: user_dependency,
    db: db_dependency,
    transaction_id: int,
    update_transaction: TransactionUpdate
):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication.')

    transaction = (
        db.query(Transactions)
        .filter(Transactions.owner_id == user.get('id'))
        .filter(Transactions.id == transaction_id)
        .first()
    )

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found."
        )

    update_data = update_transaction.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(transaction, key, value)

    db.commit()
    db.refresh(transaction)

    return transaction


# =========================
# DELETE TRANSACTION
# =========================

@app.delete("/transactions/{transaction_id}")
def delete_transaction(
    user: user_dependency,
    db: db_dependency,
    transaction_id: int
):
    if user is None:
        raise HTTPException(status_code=401, detail='Failed Authentication.')

    transaction = (
        db.query(Transactions)
        .filter(Transactions.owner_id == user.get('id'))
        .filter(Transactions.id == transaction_id)
        .first()
    )

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found."
        )

    db.query(Transactions).filter(Transactions.owner_id == user.get('id')).filter(Transactions.id == transaction_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={"message": "Transaction deleted successfully."})


