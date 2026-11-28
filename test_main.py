import pytest
from httpx import ASGITransport, AsyncClient
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.pool import StaticPool
from app.core.database import get_session
from app.main import app
# Import models so SQLModel registers all tables (User, Category, Item)
from app.schemas import User, Category, Item

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

@pytest.fixture(name="session")
def session_fixture():
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as session:
        yield session
    SQLModel.metadata.drop_all(test_engine)

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    transport = ASGITransport(app=app)
    client = AsyncClient(transport=transport, base_url="http://test")
    yield client
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_auth_and_protected_crud(client: AsyncClient):
    # 1. Try to create item WITHOUT token -> Expect 401 Unauthorized
    unauth_resp = await client.post("/api/v1/items", json={"title": "Unauthorized Item", "price": 10.0})
    assert unauth_resp.status_code == 401

    # 2. Register User 1
    u1_resp = await client.post("/api/v1/auth/register", json={
        "email": "alice@example.com",
        "password": "supersecretpassword"
    })
    assert u1_resp.status_code == 201
    user1 = u1_resp.json()
    assert user1["email"] == "alice@example.com"
    assert "hashed_password" not in user1  # Security check: hash never exposed

    # 3. Login User 1 -> Get JWT access token
    login_resp = await client.post("/api/v1/auth/login", data={
        "username": "alice@example.com",
        "password": "supersecretpassword"
    })
    assert login_resp.status_code == 200
    token1 = login_resp.json()["access_token"]
    auth_headers1 = {"Authorization": f"Bearer {token1}"}

    # 4. Check /auth/me with Bearer token
    me_resp = await client.get("/api/v1/auth/me", headers=auth_headers1)
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "alice@example.com"

    # 5. Create Item WITH User 1's token
    item_resp = await client.post("/api/v1/items", json={
        "title": "Alice's Laptop",
        "price": 1200.0
    }, headers=auth_headers1)
    assert item_resp.status_code == 201
    item = item_resp.json()
    item_id = item["id"]
    assert item["owner_id"] == user1["id"]

    # 6. Register & Login User 2 (Bob)
    await client.post("/api/v1/auth/register", json={
        "email": "bob@example.com",
        "password": "bobpassword123"
    })
    bob_login = await client.post("/api/v1/auth/login", data={
        "username": "bob@example.com",
        "password": "bobpassword123"
    })
    token2 = bob_login.json()["access_token"]
    auth_headers2 = {"Authorization": f"Bearer {token2}"}

    # 7. Bob tries to DELETE Alice's item -> Expect 403 Forbidden!
    forbidden_delete = await client.delete(f"/api/v1/items/{item_id}", headers=auth_headers2)
    assert forbidden_delete.status_code == 403
    assert "not allowed" in forbidden_delete.json()["detail"]

    # 8. Alice deletes her own item -> Expect 204 No Content
    success_delete = await client.delete(f"/api/v1/items/{item_id}", headers=auth_headers1)
    assert success_delete.status_code == 204
