from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.course_model import CourseModel
from models.student_model import StudentModel
from models.enrollment_model import EnrollmentModel

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.get("/{course_id}/students")
def get_students_by_course(course_id: int, db: Session = Depends(get_db)):
    course = (
        db.query(CourseModel)
        .filter(CourseModel.id == course_id)
        .first()
    )

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    enrollments = (
        db.query(EnrollmentModel)
        .filter(
            EnrollmentModel.course_id == course_id,
            EnrollmentModel.status.in_(["STUDYING", "COMPLETED"])
        )
        .all()
    )

    student_ids = set()
    students = []

    for enrollment in enrollments:
        if enrollment.student_id in student_ids:
            continue

        student = (
            db.query(StudentModel)
            .filter(
                StudentModel.id == enrollment.student_id,
                StudentModel.status == "ACTIVE"
            )
            .first()
        )

        if student:
            student_ids.add(student.id)
            students.append({
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email
            })

    students.sort(key=lambda x: x["full_name"])

    return {
        "course_id": course.id,
        "course_name": course.name,
        "total_students": len(students),
        "students": students
    }