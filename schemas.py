from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Any, List
from datetime import datetime
from enum import Enum

class GenderEnum(str, Enum):
    male = "male"
    female = "female"
    other = "other"

class ClassroomShorthand(BaseModel):
    id: int
    class_code: str
    class_name: str
    
    class Config:
        from_attributes = True

class StudentCreateUpdate(BaseModel):
    student_code: str = Field(min_length=3, max_length=20)
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    age: int = Field(ge=16, le=60)
    gender: GenderEnum
    class_id: int = Field(ge=1)

class StudentResponse(BaseModel):
    id: int
    student_code: str
    full_name: str
    email: str
    age: int
    gender: str
    classroom: Optional[ClassroomShorthand] = None

    class Config:
        from_attributes = True

class StandardResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[Any] = None
    timestamp: str
    path: str