import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize("idx", range(1, 41))
def test_crud_ui_001_a_040_crear_y_verificar_en_tabla_ui(page: Page, idx: int):
    page.goto(BASE_URL)
    email = f"ui_crud_{idx}@sistema.com"
    page.fill("#reg-name", f"Tabla UI {idx}")
    page.fill("#reg-email", email)
    page.fill("#reg-password", "PassTabla123!")
    page.click("#btn-register")
    expect(page.locator("#users-tbody")).to_contain_text(email)

@pytest.mark.parametrize("idx", range(1, 41))
def test_crud_ui_041_a_080_filtrar_usuario_en_buscador_ui(page: Page, idx: int):
    page.goto(BASE_URL)
    page.fill("#search-user", f"ui_crud_{idx}@sistema.com")
    expect(page.locator("#users-tbody tr")).to_have_count(1)

@pytest.mark.parametrize("idx", range(1, 31))
def test_crud_ui_081_a_110_editar_usuario_desde_ui(page: Page, idx: int):
    page.goto(BASE_URL)
    page.fill("#search-user", f"ui_crud_{idx}@sistema.com")
    page.locator("#users-tbody button.edit").first.click()
    page.fill("#edit-name", f"Editado UI {idx}")
    page.click("#btn-save-edit")
    expect(page.locator("#global-msg")).to_contain_text("actualizado correctamente")

@pytest.mark.parametrize("idx", range(1, 31))
def test_crud_ui_111_a_140_eliminar_usuario_desde_ui(page: Page, idx: int):
    page.goto(BASE_URL)
    page.fill("#search-user", f"ui_crud_{idx}@sistema.com")
    page.locator("#users-tbody button.danger").first.click()
    expect(page.locator("#global-msg")).to_contain_text("eliminado correctamente")