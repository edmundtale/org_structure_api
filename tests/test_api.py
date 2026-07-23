import pytest


async def test_create_and_read_department(client):
    # 1. Создаем головной отдел
    response = await client.post(
        "/departments/",
        json={"name": "Головной офис", "parent_id": None},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Головной офис"
    assert data["id"] == 1

    # 2. Получаем список отделов
    response = await client.get("/departments/")
    assert response.status_code == 200
    assert len(response.json()) == 1


async def test_create_employee_and_get_by_department(client):
    # 1. Создаем отдел
    dept_resp = await client.post(
        "/departments/",
        json={"name": "IT Отдел", "parent_id": None},
    )
    dept_id = dept_resp.json()["id"]

    # 2. Создаем сотрудника
    emp_resp = await client.post(
        "/employees/",
        json={
            "full_name": "Иван Иванов",
            "position": "Backend Developer",
            "hired_at": "2026-01-15",
            "department_id": dept_id,
        },
    )
    assert emp_resp.status_code == 201
    assert emp_resp.json()["full_name"] == "Иван Иванов"

    # 3. Проверяем получение сотрудников отдела
    dept_emps_resp = await client.get(f"/departments/{dept_id}/employees")
    assert dept_emps_resp.status_code == 200
    assert len(dept_emps_resp.json()) == 1
    assert dept_emps_resp.json()[0]["position"] == "Backend Developer"