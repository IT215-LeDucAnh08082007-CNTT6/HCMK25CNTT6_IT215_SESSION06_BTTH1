from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

class CourseSchema(BaseModel):
    code: str = Field(...)
    name: str = Field(..., )
    duration: int = Field(..., gt=0)
    fee: int = Field(..., ge=0)

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

@app.get("/courses", tags=["Courses"])
def get_courses():
    if not courses:
        raise HTTPException( 
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
            "message": "Hiện đang không có khóa học",
            "data": []
        }
    )
    return {
        "message": "Lấy danh sách khóa học thành công!",
        "data": courses
    }

@app.get("/courses/{course_id}", tags=["Courses"])
def get_course_info(course_id: int):
    student = next(( c for c in courses if c["id"] == course_id), None)
    if student is None:
        raise HTTPException (
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": "Không tìm thấy khóa học!",
                "data": []
            }
        )
    return {
        "message": "Lấy thông tin khóa học thành công!",
        "data": student
    }

@app.get("/course", tags=["Courses"])
def get_filter_course(
    keyword: Optional[str] = None,
    min_fee: Optional[int] = None,
    max_fee: Optional[int] = None
):
    filtered_courses = courses
    
    if keyword:
        keyword_clean = keyword.strip().lower()
        filtered_courses = [
            c for c in filtered_courses 
            if keyword_clean in c["code"].lower() or keyword_clean in c["name"].lower()
        ]

    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_fee]

    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_fee]

    if not filtered_courses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": "Không có khóa học phù hợp với yêu cầu!",
                "data": []
            }
        )

    return {
        "message": "Lấy danh sách khóa học thành công!",
        "data": filtered_courses
    }

@app.post("/courses", tags=["Courses"], status_code=201)
def add_course(course: CourseSchema):
    list_code = [c.get("code") for c in courses]
    c_id = max((c.get("id") for c in courses), default=0) +1
    new_course = {
        "id": c_id,
        "code": course.code.upper(),
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee,
    }
    if new_course.get("code") in list_code:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail= {"message": "Đã tồn tại code khóa học!"}
        )
    courses.append(new_course)
    return {
        "message": "Thêm mới khóa học thành công!",
        "data": new_course
    }

@app.put("/courses/{course_id}", tags=["Courses"])
def update_course(course_id: int, course_update: CourseSchema):
    course = next((c for c in courses if c.get("id") == course_id), None)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy khóa học cần cập nhật!"
        )
    course.update(course_update.model_dump())
    return {
        "message": "Cập nhật thông tin khóa học thành công!",
        "data": course
    }

@app.delete("/courses/{course_id}", tags=["Courses"])
def del_course(course_id: int):
    course = next((c for c in courses if c.get("id") == course_id), None)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy khóa học cần xóa!"
        )
    courses.remove(course)
    return {
        "message": "Đã xóa thành công khóa học"
    }