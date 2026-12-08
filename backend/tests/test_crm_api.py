def test_private_routes_require_auth(client):
    assert client.get("/api/leads").status_code == 401

def test_registration_login_and_lead_isolation(client, account):
    owner_lead = client.post("/api/leads", headers=account, json={"name":"Avery Contact", "email":"avery@example.com", "stage":"NEW", "deal_value":12000})
    assert owner_lead.status_code == 201
    lead_id = owner_lead.json()["id"]
    assert client.post("/api/leads", headers=account, json={"name":"Duplicate", "email":"avery@example.com"}).status_code == 400
    other = client.post("/api/auth/register", json={"full_name":"Other User", "email":"other@example.com", "password":"another-password"}).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.get("/api/leads", headers=other_headers).json() == []
    assert client.get(f"/api/leads/{lead_id}", headers=other_headers).status_code == 404
    assert client.post("/api/leads", headers=other_headers, json={"name":"Other Avery", "email":"avery@example.com"}).status_code == 201
    assert client.patch(f"/api/leads/{lead_id}/stage", headers=account, json={"stage":"QUALIFIED"}).json()["stage"] == "QUALIFIED"
    assert client.get(f"/api/leads/{lead_id}/activities", headers=account).status_code == 200
    login = client.post("/api/auth/login", json={"email":"test@example.com", "password":"secure-password"})
    assert login.status_code == 200

def test_dashboard_aggregates_account_data(client, account):
    client.post("/api/leads", headers=account, json={"name":"Won deal", "stage":"WON", "deal_value":45000})
    data = client.get("/api/dashboard", headers=account).json()
    assert data["total_leads"] == 1
    assert data["won_leads"] == 1
    assert data["pipeline_value"] == 45000

def test_follow_up_contact_note_are_linked_to_owned_lead(client, account):
    lead = client.post("/api/leads", headers=account, json={"name":"Jordan Example"}).json()
    lead_id = lead["id"]
    followup = client.post("/api/follow-ups", headers=account, json={"lead_id":lead_id,"title":"Send proposal","due_date":"2030-01-01T10:00:00Z"})
    assert followup.status_code == 201
    note = client.post(f"/api/leads/{lead_id}/notes", headers=account, json={"body":"Asked for an updated proposal."})
    assert note.status_code == 201
    contact = client.post(f"/api/leads/{lead_id}/contacts", headers=account, json={"name":"Casey Contact","email":"casey@example.com"})
    assert contact.status_code == 201
    assert len(client.get(f"/api/leads/{lead_id}/activities", headers=account).json()) >= 2

def test_follow_up_updates_and_other_accounts_cannot_access_it(client, account):
    lead = client.post("/api/leads", headers=account, json={"name":"Morgan Lead"}).json()
    followup = client.post("/api/follow-ups", headers=account, json={"lead_id":lead["id"],"title":"Call","due_date":"2030-01-01T10:00:00Z"}).json()
    other = client.post("/api/auth/register", json={"full_name":"Another User","email":"another@example.com","password":"long-enough-password"}).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.patch(f"/api/follow-ups/{followup['id']}", headers=other_headers, json={"title":"Hijack"}).status_code == 404
    assert client.patch(f"/api/follow-ups/{followup['id']}", headers=account, json={"title":"Updated call"}).json()["title"] == "Updated call"
    assert client.patch(f"/api/follow-ups/{followup['id']}/complete", headers=account).json()["status"] == "COMPLETED"

def test_invalid_lead_request_and_explainable_score(client, account):
    assert client.post("/api/leads", headers=account, json={"name":"x"}).status_code == 422
    lead = client.post("/api/leads", headers=account, json={"name":"Taylor Lead","source":"Referral","deal_value":30000,"stage":"QUALIFIED"}).json()
    assert client.patch(f"/api/leads/{lead['id']}", headers=account, json={"name":None}).status_code == 422
    score = client.get(f"/api/leads/{lead['id']}/score", headers=account)
    assert score.status_code == 200
    assert 0 <= score.json()["score"] <= 100
    assert score.json()["factors"]
    assert "not a guaranteed" in score.json()["disclaimer"]

def test_email_drafts_fail_closed_when_provider_is_not_configured(client, account, monkeypatch):
    from app.routers import crm
    lead = client.post("/api/leads", headers=account, json={"name":"Email Lead"}).json()
    monkeypatch.setattr(crm.settings, "gemini_api_key", None)
    response = client.post(f"/api/leads/{lead['id']}/email-draft", headers=account, json={"purpose":"Follow up"})
    assert response.status_code == 503

def test_email_draft_rejects_malformed_gemini_output(client, account, monkeypatch):
    import httpx
    from app.routers import crm
    lead = client.post("/api/leads", headers=account, json={"name":"Email Lead"}).json()
    monkeypatch.setattr(crm.settings, "gemini_api_key", "test-key")
    class FakeResponse:
        def raise_for_status(self): pass
        def json(self): return {"candidates":[{"content":{"parts":[{"text":"not-json"}]}}]}
    class FakeClient:
        def __init__(self, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def post(self, *args, **kwargs): return FakeResponse()
    monkeypatch.setattr(httpx, "AsyncClient", FakeClient)
    response = client.post(f"/api/leads/{lead['id']}/email-draft", headers=account, json={"purpose":"Follow up"})
    assert response.status_code == 502

def test_legacy_migration_assigns_existing_leads_to_explicit_owner():
    import os, subprocess, sys, tempfile
    from pathlib import Path
    from sqlalchemy import MetaData, Table, Column, Integer, String, ForeignKey, Index, create_engine, inspect, select, text
    backend_dir = Path(__file__).resolve().parents[1]
    fd, name = tempfile.mkstemp(prefix="crm-legacy-", suffix=".db", dir=backend_dir)
    os.close(fd)
    db_path = Path(name)
    url = "sqlite:///" + db_path.as_posix()
    legacy_engine = create_engine(url)
    metadata = MetaData()
    leads = Table("leads", metadata, Column("id", Integer, primary_key=True), Column("name", String(100), nullable=False), Column("email", String(150)))
    Table("follow_ups", metadata, Column("id", Integer, primary_key=True), Column("lead_id", ForeignKey("leads.id"), nullable=False))
    metadata.create_all(legacy_engine)
    Index("ix_leads_email", leads.c.email, unique=True).create(legacy_engine)
    with legacy_engine.begin() as connection:
        connection.execute(leads.insert().values(id=17, name="Legacy lead", email="legacy@example.com"))
    env = os.environ.copy()
    env.update({"DATABASE_URL":url,"JWT_SECRET":"migration-test-secret","LEGACY_OWNER_EMAIL":"owner@example.com","LEGACY_OWNER_NAME":"Legacy Owner","LEGACY_OWNER_PASSWORD":"legacy-password-123"})
    script = "from alembic.config import Config; from alembic import command; command.upgrade(Config('alembic.ini'), 'head')"
    try:
        subprocess.run([sys.executable, "-c", script], cwd=backend_dir, env=env, check=True, capture_output=True, text=True)
        inspector = inspect(legacy_engine)
        assert "contacts" in inspector.get_table_names()
        with legacy_engine.connect() as connection:
            assert connection.execute(text("SELECT user_id FROM leads WHERE id=17")).scalar_one() == 1
            assert connection.execute(select(Table("users", MetaData(), autoload_with=legacy_engine).c.email)).scalar_one() == "owner@example.com"
    finally:
        legacy_engine.dispose()
        db_path.unlink(missing_ok=True)

