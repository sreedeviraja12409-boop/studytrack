from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models import Course, Student
from backend.schemas import CourseCreate, CourseUpdate, StudentCreate, StudentUpdate


def get_student(db: Session, student_id: int) -> Student | None:
    return db.query(Student).filter(Student.id == student_id).first()

def get_student_course_count(db: Session, student_id: int) -> int:
    return db.query(func.count(Course.id)).filter(
        Course.student_id == student_id
    ).scalar()

def get_students(db: Session, min_age: int | None = None) -> list[Student]:
    query = db.query(Student)
    if min_age is not None:
        query = query.filter(Student.age >= min_age)
    return query.all()


def create_student(db: Session, student: StudentCreate) -> Student:
    db_student = Student(name=student.name, email=student.email, age=student.age)
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def update_student(db: Session, student: Student, student_update: StudentUpdate) -> Student:
    update_data = student_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(student, key, value)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


def delete_student(db: Session, student: Student) -> None:
    db.delete(student)
    db.commit()


def get_course(db: Session, course_id: int) -> Course | None:
    return db.query(Course).filter(Course.id == course_id).first()


def get_courses(db: Session) -> list[Course]:
    return db.query(Course).all()


def create_course(db: Session, course: CourseCreate) -> Course:
    db_course = Course(
        course_name=course.course_name,
        credits=course.credits,
        student_id=course.student_id,
    )
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course


def update_course(db: Session, course: Course, course_update: CourseUpdate) -> Course:
    update_data = course_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(course, key, value)
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


def delete_course(db: Session, course: Course) -> None:
    db.delete(course)
    db.commit()
