import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize("idx", range(1, 41))
def test_obs_001_a_040_health_endpoint_activo(playwright, idx: int):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.get("/health")
    assert res.status == 200
    assert res.json()["status"] == "healthy"

@pytest.mark.parametrize("idx", range(1, 41))
def test_obs_041_a_080_carga_frontend_y_elementos_visibles(page: Page, idx: int):
    page.goto(BASE_URL)
    expect(page.locator("h1")).to_contain_text("Sistema de Gestión de Identidad y Usuarios")
    expect(page.locator("#users-table")).to_be_visible()