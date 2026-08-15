from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, status

from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.crud import (
    create_course,
    create_student,
    delete_course,
    delete_student,
    get_course,
    get_courses,
    get_student,
    get_student_course_count,
    get_students,
    update_course,
    update_student,
)
from backend.database import Base, SessionLocal, engine
from backend.schemas import (
    AssistantSearchResult,
    AssistantSummarizeRequest,
    AssistantSummaryResponse,
    CourseCreate,
    CourseRead,
    CourseUpdate,
    StudentCreate,
    StudentRead,
    StudentUpdate,
)
from backend.algorithms import (
    binary_search_by_name,
    count_students_meeting_min_age,
    format_roster_report,
    insertion_sort_by_field,
)
from backend.ai_service import search_notes, summarize_notes
from backend.seed_data import seed_if_empty

app = FastAPI()

origins = ["http://localhost:5500", "http://127.0.0.1:5500"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()


@app.post("/students/", response_model=StudentRead, status_code=status.HTTP_201_CREATED)
def create_student_endpoint(student: StudentCreate, db: Session = Depends(get_db)):
    try:
        return create_student(db=db, student=student)
    except IntegrityError as error:
        db.rollback()
        if "UNIQUE constraint failed" in str(error):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A student with that email already exists.",
            )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not create student.")


@app.get("/students/", response_model=list[StudentRead])
def list_students(min_age: int | None = Query(None, ge=0), db: Session = Depends(get_db)):
    return get_students(db=db, min_age=min_age)


@app.get("/students/sorted", response_model=list[StudentRead])
def list_students_sorted(by: str = Query("age", regex="^(age|name)$"), db: Session = Depends(get_db)):
    students = get_students(db=db)
    student_dicts = [
        {"id": student.id, "name": student.name, "email": student.email, "age": student.age}
        for student in students
    ]
    insertion_sort_by_field(student_dicts, by)
    return student_dicts


@app.get("/students/search", response_model=StudentRead)
def search_student_by_name(name: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    students = get_students(db=db)
    student_dicts = [
        {"id": student.id, "name": student.name, "email": student.email, "age": student.age}
        for student in students
    ]
    sorted_students = sorted(student_dicts, key=lambda student: student["name"])
    result = binary_search_by_name(sorted_students, name)
    if result == -1:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return result


@app.get("/students/report")
def student_roster_report(min_age: int = Query(21, ge=0), db: Session = Depends(get_db)):
    students = get_students(db=db)
    student_dicts = [
        {"id": student.id, "name": student.name, "email": student.email, "age": student.age}
        for student in students
    ]
    report = format_roster_report(student_dicts)
    count = count_students_meeting_min_age(student_dicts, min_age)
    return {"report": report, "count_meeting_min_age": count}


@app.post("/assistant/summarize", response_model=AssistantSummaryResponse)
def assistant_summarize(request: AssistantSummarizeRequest):
    return summarize_notes(request.text)


@app.get("/assistant/search", response_model=list[AssistantSearchResult])
def assistant_search(query: str = Query("")):
    return search_notes(query)


@app.get("/students/{student_id}", response_model=StudentRead)
def read_student(student_id: int, db: Session = Depends(get_db)):
    student = get_student(db=db, student_id=student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return student


@app.get("/students/{student_id}/course-count")
def student_course_count(student_id: int, db: Session = Depends(get_db)):
    student = get_student(db=db, student_id=student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    count = get_student_course_count(db=db, student_id=student_id)
    return {"student_id": student_id, "course_count": count}


@app.patch("/students/{student_id}", response_model=StudentRead)
def patch_student(student_id: int, student_update: StudentUpdate, db: Session = Depends(get_db)):
    student = get_student(db=db, student_id=student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    try:
        return update_student(db=db, student=student, student_update=student_update)
    except IntegrityError as error:
        db.rollback()
        if "UNIQUE constraint failed" in str(error):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A student with that email already exists.",
            )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not update student.")


@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student_endpoint(student_id: int, db: Session = Depends(get_db)):
    student = get_student(db=db, student_id=student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    delete_student(db=db, student=student)
    return None


@app.post("/courses/", response_model=CourseRead, status_code=status.HTTP_201_CREATED)
def create_course_endpoint(course: CourseCreate, db: Session = Depends(get_db)):
    try:
        return create_course(db=db, course=course)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not create course.")


@app.get("/courses/", response_model=list[CourseRead])
def list_courses(db: Session = Depends(get_db)):
    return get_courses(db=db)


@app.get("/courses/{course_id}", response_model=CourseRead)
def read_course(course_id: int, db: Session = Depends(get_db)):
    course = get_course(db=db, course_id=course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return course


@app.patch("/courses/{course_id}", response_model=CourseRead)
def patch_course(course_id: int, course_update: CourseUpdate, db: Session = Depends(get_db)):
    course = get_course(db=db, course_id=course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    try:
        return update_course(db=db, course=course, course_update=course_update)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not update course.")


@app.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course_endpoint(course_id: int, db: Session = Depends(get_db)):
    course = get_course(db=db, course_id=course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    delete_course(db=db, course=course)
    return None

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
