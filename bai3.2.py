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

    students = (
        db.query(StudentModel)
        .join(
            EnrollmentModel,
            StudentModel.id == EnrollmentModel.student_id
        )
        .filter(
            EnrollmentModel.course_id == course_id,
            EnrollmentModel.status.in_(["STUDYING", "COMPLETED"]),
            StudentModel.status == "ACTIVE"
        )
        .distinct()
        .order_by(StudentModel.full_name)
        .all()
    )

    return {
        "course_id": course.id,
        "course_name": course.name,
        "total_students": len(students),
        "students": [
            {
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email
            }
            for student in students
        ]
    }