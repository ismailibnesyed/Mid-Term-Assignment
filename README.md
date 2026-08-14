# Expense Tracker API

A modern REST API for tracking income and expenses built with FastAPI and SQLAlchemy.

## Features

- 🔐 **User Authentication** - Secure registration and login with JWT tokens
- 💰 **Transaction Management** - Create, read, update, and delete transactions
- 🔍 **Advanced Filtering** - Filter transactions by type, category, and amount range
- 🗄️ **Database Support** - SQLite (default) or PostgreSQL
- ✅ **Test Suite** - Comprehensive unit tests included
- 📝 **API Documentation** - Auto-generated Swagger documentation

## Tech Stack

- **Framework**: FastAPI 0.104.1
- **Database ORM**: SQLAlchemy 2.0.23
- **Authentication**: JWT with python-jose and passlib
- **Password Hashing**: bcrypt
- **Testing**: pytest
- **Web Server**: Uvicorn

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd expense
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   uvicorn main:app --reload
   ```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "password123"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=username&password=password123
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### Transactions

#### Get All Transactions
```http
GET /transactions
Authorization: Bearer <access_token>
```

#### Get Specific Transaction
```http
GET /transactions/{transaction_id}
Authorization: Bearer <access_token>
```

#### Filter Transactions
```http
GET /transactions/filter?type=expense&category=Food&minimum_amount=10&maximum_amount=100
Authorization: Bearer <access_token>
```

#### Create Transaction
```http
POST /transactions
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "id": 1,
  "title": "Grocery Shopping",
  "amount": 50.00,
  "type": "expense",
  "category": "Food",
  "date": "2026-08-14"
}
```

#### Update Transaction
```http
PUT /transactions/{transaction_id}
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "title": "Updated Title",
  "amount": 75.00
}
```

#### Delete Transaction
```http
DELETE /transactions/{transaction_id}
Authorization: Bearer <access_token>
```

## Database Configuration

### SQLite (Default)
Database file is created automatically at `./expensetracker.db`

### PostgreSQL
To use PostgreSQL, uncomment and modify the connection URL in `database.py`:
```python
SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:your_password@your_host:5432/ExpenseTrackerDatabase'
```

## Testing

Run the test suite:
```bash
pytest
```

Run specific test file:
```bash
pytest test/test_transactions.py
```

Run with coverage:
```bash
pytest --cov=.
```

## Project Structure

```
expense/
├── main.py                 # FastAPI app and transaction routes
├── models.py              # SQLAlchemy database models
├── database.py            # Database configuration
├── requirements.txt       # Project dependencies
├── router/
│   └── auth.py           # Authentication routes and JWT logic
└── test/
    ├── __init__.py
    ├── test_main.py      # Main app tests
    └── test_transactions.py  # Transaction endpoint tests
```

## Transaction Model

```json
{
  "id": "integer",
  "title": "string",
  "amount": "float",
  "type": "income|expense",
  "category": "string",
  "date": "YYYY-MM-DD",
  "owner_id": "integer"
}
```

## User Model

```json
{
  "id": "integer",
  "email": "string (unique)",
  "username": "string (unique)",
  "hashed_password": "string"
}
```

## Security

- Passwords are hashed using bcrypt
- JWT tokens expire after 30 minutes
- Authentication required for all transaction endpoints
- Users can only access their own transactions

## Error Handling

The API returns appropriate HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad request
- `401` - Authentication failed
- `404` - Resource not found

## Future Enhancements

- [ ] Budget tracking and limits
- [ ] Expense reports and analytics
- [ ] Data export (CSV, PDF)
- [ ] Multiple currency support
- [ ] Recurring transactions
- [ ] Expense categories presets
- [ ] Mobile app
- [ ] Real-time notifications

## License

This project is licensed under the MIT License.

## Support

For issues or questions, please open an issue on GitHub.
