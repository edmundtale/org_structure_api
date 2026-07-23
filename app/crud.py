from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete

from app.models import Department, Employee
from app.schemas import DepartmentCreate, DepartmentUpdate, EmployeeCreate, EmployeeUpdate


# ==========================================
# CRUD ДЛЯ ПОДРАЗДЕЛЕНИЙ (Department)
# ==========================================

async def create_department(session: AsyncSession, department_in: DepartmentCreate) -> Department:
    """Создание нового подразделения"""
    new_dept = Department(**department_in.model_dump())
    session.add(new_dept)
    await session.commit()
    await session.refresh(new_dept)
    return new_dept


async def get_departments(session: AsyncSession) -> List[Department]:
    """Получение всех подразделений"""
    result = await session.execute(select(Department))
    return list(result.scalars().all())


async def get_department_by_id(session: AsyncSession, dept_id: int) -> Optional[Department]:
    """Получение подразделения по ID"""
    result = await session.execute(select(Department).filter(Department.id == dept_id))
    return result.scalars().first()


async def update_department(
        session: AsyncSession, dept_id: int, dept_in: DepartmentUpdate
) -> Optional[Department]:
    """Обновление данных подразделения"""
    dept = await get_department_by_id(session, dept_id)
    if not dept:
        return None

    update_data = dept_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(dept, key, value)

    await session.commit()
    await session.refresh(dept)
    return dept


async def delete_department(session: AsyncSession, dept_id: int) -> bool:
    """Удаление подразделения"""
    dept = await get_department_by_id(session, dept_id)
    if not dept:
        return False
    await session.delete(dept)
    await session.commit()
    return True


# ==========================================
# CRUD ДЛЯ СОТРУДНИКОВ (Employee)
# ==========================================

async def create_employee(session: AsyncSession, employee_in: EmployeeCreate) -> Employee:
    """Создание нового сотрудника"""
    new_emp = Employee(**employee_in.model_dump())
    session.add(new_emp)
    await session.commit()
    await session.refresh(new_emp)
    return new_emp


async def get_employees(session: AsyncSession) -> List[Employee]:
    """Получение всех сотрудников"""
    result = await session.execute(select(Employee))
    return list(result.scalars().all())


async def get_employee_by_id(session: AsyncSession, emp_id: int) -> Optional[Employee]:
    """Получение сотрудника по ID"""
    result = await session.execute(select(Employee).filter(Employee.id == emp_id))
    return result.scalars().first()


async def update_employee(
        session: AsyncSession, emp_id: int, employee_in: EmployeeUpdate
) -> Optional[Employee]:
    """Обновление данных сотрудника (например, перевод в другой отдел)"""
    emp = await get_employee_by_id(session, emp_id)
    if not emp:
        return None

    update_data = employee_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(emp, key, value)

    await session.commit()
    await session.refresh(emp)
    return emp


async def delete_employee(session: AsyncSession, emp_id: int) -> bool:
    """Удаление сотрудника"""
    emp = await get_employee_by_id(session, emp_id)
    if not emp:
        return False
    await session.delete(emp)
    await session.commit()
    return True


# Добавьте эти функции в конец app/crud.py

async def get_employees_paginated(
        session: AsyncSession, skip: int = 0, limit: int = 100
) -> List[Employee]:
    """Получение списка сотрудников с пагинацией"""
    result = await session.execute(
        select(Employee).offset(skip).limit(limit)
    )
    return list(result.scalars().all())


async def get_department_ids_recursive(
        session: AsyncSession, dept_id: int
) -> List[int]:
    """Вспомогательная функция: получает ID подразделения и всех его дочерних подразделений"""
    all_depts = await get_departments(session)

    dept_ids = [dept_id]

    def collect_children(parent: int):
        for d in all_depts:
            if d.parent_id == parent:
                dept_ids.append(d.id)
                collect_children(d.id)

    collect_children(dept_id)
    return dept_ids


async def get_employees_by_department(
        session: AsyncSession, dept_id: int, include_children: bool = False
) -> List[Employee]:
    """Получение сотрудников подразделения (с опцией включения дочерних отделов)"""
    if include_children:
        target_ids = await get_department_ids_recursive(session, dept_id)
        result = await session.execute(
            select(Employee).filter(Employee.department_id.in_(target_ids))
        )
    else:
        result = await session.execute(
            select(Employee).filter(Employee.department_id == dept_id)
        )
    return list(result.scalars().all())





