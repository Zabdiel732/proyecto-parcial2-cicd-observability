import pytest
from playwright.sync_api import Page, APIRequestContext, expect

BASE_URL = "http://127.0.0.1:8000"

def test_login_001_admin_api_exitoso(playwright):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.post("/api/login", data={"email": "admin@sistema.com", "password": "AdminPass123!"})
    assert res.status == 200
    assert "token" in res.json()

def test_login_002_admin_ui_exitoso(page: Page):
    page.goto(BASE_URL)
    page.fill("#login-email", "admin@sistema.com")
    page.fill("#login-password", "AdminPass123!")
    page.click("#btn-login")
    expect(page.locator("#global-msg")).to_contain_text("Login exitoso")

@pytest.mark.parametrize("bad_pass", [f"WrongPass{i}!" for i in range(1, 65)])
def test_login_003_a_066_passwords_invalidos_api(playwright, bad_pass: str):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.post("/api/login", data={"email": "admin@sistema.com", "password": bad_pass})
    assert res.status == 401

@pytest.mark.parametrize("bad_email", [f"noexiste{i}@sistema.com" for i in range(1, 65)])
def test_login_067_a_130_emails_inexistentes_api(playwright, bad_email: str):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.post("/api/login", data={"email": bad_email, "password": "AdminPass123!"})
    assert res.status == 401