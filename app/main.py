from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app import crud, schemas

app = FastAPI(
    title="Organization Structure API",
    description="API для управления организационной структурой предприятия",
    version="1.0.0",
)


# ==========================================
# ВНОМОГАТЕЛЬНЫЕ ФУНКЦИИ (Иерархия)
# ==========================================

def build_department_tree(
        departments: List[schemas.DepartmentResponse], parent_id: int | None = None
) -> List[schemas.DepartmentTreeResponse]:
    """Рекурсивно строит дерево подразделений"""
    tree = []
    for dept in departments:
        if dept.parent_id == parent_id:
            children = build_department_tree(departments, parent_id=dept.id)
            tree_node = schemas.DepartmentTreeResponse(
                id=dept.id,
                name=dept.name,
                parent_id=dept.parent_id,
                children=children,
            )
            tree.append(tree_node)
    return tree


# ==========================================
# ЭНДПОИНТЫ ДЛЯ ПОДРАЗДЕЛЕНИЙ (Departments)
# ==========================================

@app.post("/departments/", response_model=schemas.DepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(
        dept_in: schemas.DepartmentCreate, db: AsyncSession = Depends(get_db)
):
    """Создать новое подразделение"""
    if dept_in.parent_id:
        parent = await crud.get_department_by_id(db, dept_in.parent_id)
        if not parent:
            raise HTTPException(
                status_code=400, detail="Родительское подразделение не найдено"
            )
    return await crud.create_department(db, dept_in)


@app.get("/departments/", response_model=List[schemas.DepartmentResponse])
async def read_departments(db: AsyncSession = Depends(get_db)):
    """Получить плоский список всех подразделений"""
    return await crud.get_departments(db)


@app.get("/departments/tree", response_model=List[schemas.DepartmentTreeResponse])
async def read_departments_tree(db: AsyncSession = Depends(get_db)):
    """Получить подразделения в виде иерархического дерева"""
    departments = await crud.get_departments(db)
    dept_schemas = [schemas.DepartmentResponse.model_validate(d) for d in departments]
    return build_department_tree(dept_schemas)


@app.get("/departments/{dept_id}", response_model=schemas.DepartmentResponse)
async def read_department(dept_id: int, db: AsyncSession = Depends(get_db)):
    """Получить подразделение по ID"""
    dept = await crud.get_department_by_id(db, dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Подразделение не найдено")
    return dept


@app.put("/departments/{dept_id}", response_model=schemas.DepartmentResponse)
async def update_department(
        dept_id: int, dept_in: schemas.DepartmentUpdate, db: AsyncSession = Depends(get_db)
):
    """Обновить данные подразделения"""
    dept = await crud.update_department(db, dept_id, dept_in)
    if not dept:
        raise HTTPException(status_code=404, detail="Подразделение не найдено")
    return dept


@app.delete("/departments/{dept_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(dept_id: int, db: AsyncSession = Depends(get_db)):
    """Удалить подразделение"""
    success = await crud.delete_department(db, dept_id)
    if not success:
        raise HTTPException(status_code=404, detail="Подразделение не найдено")


# ==========================================
# ЭНДПОИНТЫ ДЛЯ СОТРУДНИКОВ (Employees)
# ==========================================

@app.post("/employees/", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED)
async def create_employee(
        employee_in: schemas.EmployeeCreate, db: AsyncSession = Depends(get_db)
):
    """Создать нового сотрудника"""
    dept = await crud.get_department_by_id(db, employee_in.department_id)
    if not dept:
        raise HTTPException(status_code=400, detail="Указанное подразделение не существует")
    return await crud.create_employee(db, employee_in)


@app.get("/employees/", response_model=List[schemas.EmployeeResponse])
async def read_employees(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список сотрудников с пагинацией (skip - пропустить, limit - количество)"""
    return await crud.get_employees_paginated(db, skip=skip, limit=limit)


@app.get("/employees/{emp_id}", response_model=schemas.EmployeeResponse)
async def read_employee(emp_id: int, db: AsyncSession = Depends(get_db)):
    """Получить информацию о сотруднике по ID"""
    emp = await crud.get_employee_by_id(db, emp_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return emp


@app.put("/employees/{emp_id}", response_model=schemas.EmployeeResponse)
async def update_employee(
        emp_id: int, employee_in: schemas.EmployeeUpdate, db: AsyncSession = Depends(get_db)
):
    """Обновить данные сотрудника (в т.ч. перевести в другой отдел)"""
    if employee_in.department_id:
        dept = await crud.get_department_by_id(db, employee_in.department_id)
        if not dept:
            raise HTTPException(status_code=400, detail="Указанное подразделение не существует")

    emp = await crud.update_employee(db, emp_id, employee_in)
    if not emp:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return emp


@app.delete("/employees/{emp_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee(emp_id: int, db: AsyncSession = Depends(get_db)):
    """Удалить сотрудника"""
    success = await crud.delete_employee(db, emp_id)
    if not success:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")


@app.get("/departments/{dept_id}/employees", response_model=List[schemas.EmployeeResponse])
async def read_department_employees(
        dept_id: int,
        include_children: bool = False,
        db: AsyncSession = Depends(get_db)
):
    """
    Получить сотрудников подразделения.
    - include_children=False: только сотрудники этого отдела
    - include_children=True: сотрудники этого отдела и всех его подотделов
    """
    dept = await crud.get_department_by_id(db, dept_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Подразделение не найдено")

    return await crud.get_employees_by_department(db, dept_id, include_children=include_children)


