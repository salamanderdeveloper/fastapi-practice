# FastAPI Backend from Scratch

A clean, production-ready, modular FastAPI starter backend built with **SQLModel (SQLAlchemy + Pydantic)**, **SQLite / PostgreSQL**, and **JWT Authentication**.

---

## Architecture Overview

```mermaid
graph TD
    Client["Client / Frontend / Swagger UI"]
    
    subgraph FastAPI App ["FastAPI Application (app/main.py)"]
        RouterAuth["Auth Router (/api/v1/auth)"]
        RouterItems["Items Router (/api/v1/items)"]
        RouterCats["Categories Router (/api/v1/categories)"]
        
        DepsAuth["get_current_user (app/core/deps.py)"]
        DepsDB["get_session (app/core/database.py)"]
    end
    
    subgraph Data & Storage ["Database & Storage"]
        Engine["SQLModel / SQLAlchemy Engine"]
        DB[("SQLite: items.db / Supabase PostgreSQL")]
    end

    Client -->|HTTP Requests| RouterAuth
    Client -->|HTTP Requests| RouterItems
    Client -->|HTTP Requests| RouterCats
    
    RouterAuth -->|OAuth2 / Password Hash| DepsAuth
    RouterItems -->|Authorization Guard| DepsAuth
    
    RouterAuth -->|Session Dependency| DepsDB
    RouterItems -->|Session Dependency| DepsDB
    RouterCats -->|Session Dependency| DepsDB
    
    DepsDB --> Engine
    Engine --> DB
```

---

## Authentication & Security Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant API as FastAPI Backend
    participant Security as Security / Bcrypt
    participant DB as Database (items.db)

    Note over User,DB: 1. User Registration
    User->>API: POST /api/v1/auth/register (email, password)
    API->>Security: hash_password(password)
    Security-->>API: bcrypt hash string
    API->>DB: INSERT INTO user (email, hashed_password)
    API-->>User: 201 Created (UserResponse without password hash)

    Note over User,DB: 2. User Login
    User->>API: POST /api/v1/auth/login (username=email, password)
    API->>DB: SELECT * FROM user WHERE email = ?
    API->>Security: verify_password(password, user.hashed_password)
    Security-->>API: True
    API->>Security: create_access_token(user.id)
    API-->>User: 200 OK {"access_token": "...", "token_type": "bearer"}

    Note over User,DB: 3. Protected Request (Create Item)
    User->>API: POST /api/v1/items (Header: "Authorization: Bearer <token>")
    API->>Security: decode_access_token(token)
    API->>DB: Fetch user by token user_id
    API->>DB: INSERT INTO item (..., owner_id = user.id)
    API-->>User: 201 Created (ItemResponse)
```

---

## Database Relational Model (One-to-Many)

```mermaid
erDiagram
    USER ||--o{ ITEM : owns
    CATEGORY ||--o{ ITEM : contains

    USER {
        int id PK
        string email UK
        string hashed_password
        boolean is_active
    }

    CATEGORY {
        int id PK
        string name
        string description
    }

    ITEM {
        int id PK
        string title
        string description
        float price
        boolean is_active
        int category_id FK
        int owner_id FK
    }
```

---

## Project Structure

```text
fastapi-practice/
├── app/
│   ├── core/
│   │   ├── config.py         # Application settings (Pydantic Settings & JWT config)
│   │   ├── database.py       # Engine creation, table init, and session generator
│   │   ├── deps.py           # Dependency injection (get_current_user guard)
│   │   └── security.py       # Bcrypt password hashing & JWT encoding/decoding
│   ├── routers/
│   │   ├── auth.py           # /register, /login, /me endpoints
│   │   ├── categories.py     # CRUD operations for categories
│   │   └── items.py          # CRUD operations for items (with ownership check)
│   ├── schemas/
│   │   ├── __init__.py       # Package exports
│   │   └── models.py         # SQLModel database tables and Pydantic schemas
│   └── main.py               # FastAPI instance creation and router mounting
├── main.py                   # Root entrypoint for development servers
├── pytest.ini                # Pytest async test configurations
├── test_main.py              # Automated integration tests
├── items.db                  # Local SQLite database (created on startup)
└── .venv/                    # Isolated virtual environment
```

---

## Key Concepts Mastered

1. **Virtual Environment (`.venv`)**:
   - Installed via `uv` to keep dependencies isolated without requiring system root privileges.
2. **Pydantic Schemas vs. Database Models**:
   - `ItemBase`: Shared fields and validation rules (`gt=0`, `min_length=1`).
   - `Item(ItemBase, table=True)`: Creates the physical database table.
   - `ItemCreate` / `ItemUpdate`: Request payloads (partial updates with `exclude_unset=True`).
   - `ItemResponse`: Outgoing JSON serialization (never exposing private fields like passwords).
3. **Database Relationships**:
   - Foreign key constraints (`category_id`, `owner_id`).
   - Bidirectional navigation using `Relationship(back_populates=...)`.
   - Lazy loading in nested response models (`CategoryWithItemsResponse`, `ItemWithDetailsResponse`).
4. **JWT Security & Password Hashing**:
   - Passwords are one-way hashed using **bcrypt** before storage.
   - Stateless authentication using signed **JWT access tokens** (`HS256`).
   - Resource authorization: users can read public items, but can only update or delete items they own (`owner_id == current_user.id`).
5. **FastAPI Dependency Injection (`Depends`)**:
   - `session: Session = Depends(get_session)`: Safely opens and closes database connections per request.
   - `current_user: User = Depends(get_current_user)`: Extracts, decodes, and validates bearer tokens.
6. **Automated Testing**:
   - Runs tests in-memory using `pytest` and `httpx.AsyncClient` with `StaticPool` database rollback fixtures.

---

## How to Run Locally

### 1. Activate Virtual Environment
```bash
source .venv/bin/activate
```

### 2. Start the Development Server
```bash
fastapi dev main.py
# or: uvicorn main:app --reload
```

### 3. Open Interactive API Documentation
- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### 4. Run the Test Suite
```bash
pytest -v
```

---

## Switching to PostgreSQL / Supabase

To connect this backend to a cloud PostgreSQL instance like Supabase:
1. Open [app/core/config.py](file:///home/Test/work/fastapi-practice/app/core/config.py).
2. Update `DATABASE_URL` (or set the environment variable):
   ```env
   DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
   ```
Because of SQLModel/SQLAlchemy's database abstraction, all schemas, relationships, queries, and endpoints work immediately without code changes!
