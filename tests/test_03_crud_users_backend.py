import pytest

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize("idx", range(1, 46))
def test_crud_api_001_a_045_ciclo_completo_create_read_update_delete(playwright, idx: int):
    api = playwright.request.new_context(base_url=BASE_URL)
    # CREATE
    c_res = api.post("/api/register", data={
        "name": f"CRUD API {idx}",
        "email": f"crud_api_{idx}@sistema.com",
        "password": "CrudPass123!"
    })
    assert c_res.status == 201
    uid = c_res.json()["id"]

    # READ
    r_res = api.get(f"/api/users/{uid}")
    assert r_res.status == 200
    assert r_res.json()["name"] == f"CRUD API {idx}"

    # UPDATE
    u_res = api.put(f"/api/users/{uid}", data={
        "name": f"CRUD API Actualizado {idx}",
        "email": f"crud_api_{idx}@sistema.com",
        "role": "admin"
    })
    assert u_res.status == 200
    assert u_res.json()["role"] == "admin"

    # DELETE
    d_res = api.delete(f"/api/users/{uid}")
    assert d_res.status == 200

@pytest.mark.parametrize("fake_id", range(9000, 9050))
def test_crud_api_046_a_095_get_usuario_inexistente_404(playwright, fake_id: int):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.get(f"/api/users/{fake_id}")
    assert res.status == 404

@pytest.mark.parametrize("fake_id", range(9100, 9146))
def test_crud_api_096_a_140_delete_usuario_inexistente_404(playwright, fake_id: int):
    api = playwright.request.new_context(base_url=BASE_URL)
    res = api.delete(f"/api/users/{fake_id}")
    assert res.status == 404