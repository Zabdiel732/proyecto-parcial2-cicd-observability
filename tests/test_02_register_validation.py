import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize("idx", range(1, 66))
def test_reg_001_a_065_registro_usuarios_validos_api(playwright, idx: int):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.post("/api/register", data={
        "name": f"Usuario QA {idx}",
        "email": f"qa_reg_{idx}@sistema.com",
        "password": f"ClaveSegura{idx}!",
        "role": "user"
    })
    assert res.status == 201
    assert res.json()["email"] == f"qa_reg_{idx}@sistema.com"

@pytest.mark.parametrize("idx", range(1, 36))
def test_reg_066_a_100_registro_duplicado_rechazado_api(playwright, idx: int):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.post("/api/register", data={
        "name": "Duplicado",
        "email": "admin@sistema.com",
        "password": "AdminPass123!"
    })
    assert res.status == 409

@pytest.mark.parametrize("short_pwd", [f"12{i}" for i in range(1, 21)])
def test_reg_101_a_120_password_corto_rechazado(playwright, short_pwd: str):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.post("/api/register", data={
        "name": "Test Corto",
        "email": f"corto_{short_pwd}@sistema.com",
        "password": short_pwd
    })
    assert res.status == 400

@pytest.mark.parametrize("ui_idx", range(1, 11))
def test_reg_121_a_130_registro_desde_frontend_ui(page: Page, ui_idx: int):
    page.goto(BASE_URL)
    page.fill("#reg-name", f"Frontend User {ui_idx}")
    page.fill("#reg-email", f"ui_user_{ui_idx}@sistema.com")
    page.fill("#reg-password", "PassFrontend123!")
    page.click("#btn-register")
    expect(page.locator("#global-msg")).to_contain_text("Usuario registrado correctamente")