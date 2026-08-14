from datetime import date
from test.test_main import client
from main import app
from fastapi import status
from router.auth import get_current_user
from database import SessionLocal
from models import Transactions

def override_get_current_user():
    return {
        'id': 1,
        'username' : 'testuser'
    }

def test_transactions():
    db = SessionLocal()

    db.query(Transactions).filter(Transactions.id == 999).delete()

    transaction = Transactions(
        id = 999,
        title = 'Testing',
        amount = 100.0,
        type = 'expense',
        category = 'Testing',
        date = date.today(),
        owner_id = 1
    )

    db.add(transaction)
    db.commit()

app.dependency_overrides[get_current_user] = override_get_current_user

def test_read_transactions():
    response = client.get('/transactions')
    assert response.status_code == status.HTTP_200_OK

# =========================
# Test SPECIFIC TRANSACTION
# =========================

def test_read_specific_transactions():
    response = client.get('/transactions/999')
    assert response.status_code == status.HTTP_200_OK

# =========================
# Test create TRANSACTION
# =========================

def test_create_transaction():
    db = SessionLocal()

    db.query(transactions).filter(transactions.id == 999).delete()
    db.commit()

    request_data = {
        "id": 999,
        "title": "string",
        "amount": 1,
        "type": "expense",
        "category": "string",
        "date": str(date.today())
    }
    response = client.post('/transactions', json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["title"] == "string"


# =========================
# Test update TRANSACTION
# =========================

def test_update_transaction():
    request_data = {
        "title": "updated"
    }
    response = client.put('/transactions/999', json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["title"] == "updated"

# =========================
# Test Delete TRANSACTION
# =========================

def test_delete_transaction():
    response = client.delete('/transactions/999')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"message": "Transaction deleted successfully."}
