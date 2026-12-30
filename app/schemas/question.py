from pydantic import BaseModel, ConfigDict, Field


class TestCaseIn(BaseModel):
    input: str = ""
    output: str = ""


class TestCaseCreate(BaseModel):
    input: str = ""
    output: str = ""
    question_id: int = Field(default=0, alias="questionID")

    model_config = ConfigDict(populate_by_name=True)


class TestCaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    input: str
    output: str
    question_id: int = Field(alias="questionID")


class QuestionCreate(BaseModel):
    question: str = ""
    set: int = 0
    difficulty: str = ""
    test_cases: list[TestCaseIn] = Field(default=[], alias="testCaseId")

    model_config = ConfigDict(populate_by_name=True)


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    question: str
    set: int
    difficulty: str
    test_cases: list[TestCaseOut] = Field(alias="testCaseId")
