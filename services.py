from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import Optional
import models
import schemas

def get_all_students(db: Session, search: Optional[str] = None, class_id: Optional[int] = None):
    query = db.query(models.Student)
    if class_id:
        query = query.filter(models.Student.class_id == class_id)
    if search:
        query = query.filter(
            (models.Student.full_name.contains(search)) |
            (models.Student.student_code.contains(search)) |
            (models.Student.email.contains(search))
        )
    return query.all()

def get_student_by_id(db: Session, student_id: int):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    return student

def validate_classroom(db: Session, class_id: int, exclude_student_id: Optional[int] = None):
    classroom = db.query(models.Classroom).filter(models.Classroom.id == class_id).first()
    if not classroom:
        raise HTTPException(status_code=400, detail="Lớp học không tồn tại")
    
    if classroom.status != "active":
        raise HTTPException(status_code=400, detail="Lớp học hiện tại không hoạt động (inactive)")
        
    query = db.query(models.Student).filter(models.Student.class_id == class_id)
    if exclude_student_id:
        query = query.filter(models.Student.id != exclude_student_id)
    current_count = query.count()
    
    if current_count >= classroom.max_students:
        raise HTTPException(status_code=400, detail="Lớp học đã đủ số lượng sinh viên tối đa")

def create_student(db: Session, student_in: schemas.StudentCreate):
    if db.query(models.Student).filter(models.Student.student_code == student_in.student_code).first():
        raise HTTPException(status_code=400, detail="Mã sinh viên đã tồn tại")
        
    if db.query(models.Student).filter(models.Student.email == student_in.email).first():
        raise HTTPException(status_code=400, detail="Email sinh viên đã tồn tại")
        
    validate_classroom(db, student_in.class_id)
    
    db_student = models.Student(**student_in.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

def update_student(db: Session, student_id: int, student_in: schemas.StudentUpdate):
    db_student = get_student_by_id(db, student_id)
    
    dup_code = db.query(models.Student).filter(models.Student.student_code == student_in.student_code).first()
    if dup_code and dup_code.id != student_id:
        raise HTTPException(status_code=400, detail="Mã sinh viên đã bị trùng với sinh viên khác")
        
    dup_email = db.query(models.Student).filter(models.Student.email == student_in.email).first()
    if dup_email and dup_email.id != student_id:
        raise HTTPException(status_code=400, detail="Email đã bị trùng với sinh viên khác")
        
    if db_student.class_id != student_in.class_id:
        validate_classroom(db, student_in.class_id, exclude_student_id=student_id)
        
    for key, value in student_in.model_dump().items():
        setattr(db_student, key, value)
    db.commit()
    db.refresh(db_student)
    return db_student