from datetime import date
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

# ==========================================
# СХЕМЫ ДЛЯ СОТРУДНИКОВ (Employee)
# ==========================================

# Базовая схема с общими полями
class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    position: str
    salary: float
    hired_at: date
    department_id: int

# Схема для создания сотрудника (передается в POST-запросе)
class EmployeeCreate(EmployeeBase):
    pass

# Схема для обновления данных сотрудника (все поля опциональны)
class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    position: Optional[str] = None
    salary: Optional[float] = None
    hired_at: Optional[date] = None
    department_id: Optional[int] = None

# Схема для чтения данных сотрудника (возвращается из API)
class EmployeeResponse(EmployeeBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# СХЕМЫ ДЛЯ ПОДРАЗДЕЛЕНИЙ (Department)
# ==========================================

# Базовая схема
class DepartmentBase(BaseModel):
    name: str
    parent_id: Optional[int] = None

# Схема для создания подразделения
class DepartmentCreate(DepartmentBase):
    pass

# Схема для обновления подразделения
class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None

# Схема для чтения подразделения (плоский список)
class DepartmentResponse(DepartmentBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

# Схема для древовидного представления подразделений (иерархия)
class DepartmentTreeResponse(DepartmentResponse):
    children: List["DepartmentTreeResponse"] = []

    model_config = ConfigDict(from_attributes=True)