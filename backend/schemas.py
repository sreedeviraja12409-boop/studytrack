from pydantic import BaseModel, Field, ConfigDict, field_validator


class CourseBase(BaseModel):
    course_name: str
    credits: int = Field(..., ge=1, le=6)

    model_config = ConfigDict(from_attributes=True)


class CourseCreate(CourseBase):
    student_id: int


class CourseRead(CourseBase):
    id: int
    student_id: int


class CourseUpdate(BaseModel):
    course_name: str | None = None
    credits: int | None = Field(None, ge=1, le=6)
    student_id: int | None = None

    model_config = ConfigDict(from_attributes=True)


class StudentBase(BaseModel):
    name: str
    email: str
    age: int = Field(..., gt=0)

    model_config = ConfigDict(from_attributes=True)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        if "@" not in value:
            raise ValueError("Email must contain '@'.")
        return value


class StudentCreate(StudentBase):
    pass


class StudentRead(StudentBase):
    id: int


class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    age: int | None = Field(None, gt=0)

    model_config = ConfigDict(from_attributes=True)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        if value is None:
            return value
        if "@" not in value:
            raise ValueError("Email must contain '@'.")
        return value


class AssistantSummarizeRequest(BaseModel):
    text: str

    model_config = ConfigDict(from_attributes=True)


class AssistantSummaryResponse(BaseModel):
    topic: str
    key_points: list[str]
    difficulty: str


class AssistantSearchResult(BaseModel):
    id: int
    text: str
    score: float
