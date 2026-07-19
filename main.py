from fastapi import FastAPI, Depends, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Optional, Any

import models
import schemas
import services
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hệ thống Quản lý Sinh viên API")

def make_api_response(status_code: int, message: str, data: Any = None, error: Any = None, path: str = ""):
    current_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": current_time,
            "path": path
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_messages = [f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in errors]
    return make_api_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu đầu vào không hợp lệ",
        error=error_messages,
        path=request.url.path
    )

from fastapi.exceptions import HTTPException as FastAPIHTTPException
@app.exception_handler(FastAPIHTTPException)
async def http_exception_handler(request: Request, exc: FastAPIHTTPException):
    return make_api_response(
        status_code=exc.status_code,
        message=exc.detail,
        path=request.url.path
    )

@app.get("/students", response_model=schemas.APIResponse)
def get_all_students(
    request: Request, 
    search: Optional[str] = None, 
    class_id: Optional[int] = None, 
    db: Session = Depends(get_db)
):
    students = services.get_all_students(db, search=search, class_id=class_id)
    data_list = [schemas.StudentResponseData.model_validate(s).model_dump() for s in students]
    return make_api_response(
        status_code=status.HTTP_200_OK, 
        message="Lấy danh sách sinh viên thành công", 
        data=data_list, 
        path=request.url.path
    )

@app.get("/students/{student_id}", response_model=schemas.APIResponse)
def get_student_detail(request: Request, student_id: int, db: Session = Depends(get_db)):
    student = services.get_student_by_id(db, student_id)
    data = schemas.StudentResponseData.model_validate(student).model_dump()
    return make_api_response(
        status_code=status.HTTP_200_OK, 
        message="Lấy chi tiết sinh viên thành công", 
        data=data, 
        path=request.url.path
    )

@app.post("/students", response_model=schemas.APIResponse, status_code=201)
def create_new_student(request: Request, student_in: schemas.StudentCreate, db: Session = Depends(get_db)):
    new_student = services.create_student(db, student_in)
    data = schemas.StudentResponseData.model_validate(new_student).model_dump()
    return make_api_response(
        status_code=status.HTTP_201_CREATED, 
        message="Thêm mới sinh viên thành công", 
        data=data, 
        path=request.url.path
    )

@app.put("/students/{student_id}", response_model=schemas.APIResponse)
def update_student_info(
    request: Request, 
    student_id: int, 
    student_in: schemas.StudentUpdate, 
    db: Session = Depends(get_db)
):
    updated_student = services.update_student(db, student_id, student_in)
    data = schemas.StudentResponseData.model_validate(updated_student).model_dump()
    return make_api_response(
        status_code=status.HTTP_200_OK, 
        message="Cập nhật thông tin sinh viên thành công", 
        data=data, 
        path=request.url.path
    )