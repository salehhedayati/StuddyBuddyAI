from typing import List
from pydantic import BaseModel, Field, field_validator


class MCQQuestion(BaseModel):
    question: str = Field(description="The question text")
    options: List[str] = Field(description="List of 4 options")
    correct_answer: str = Field(description="The correct answer from the options")

    @field_validator("question", mode='before')
    def clean_question(cls, v):
        if isinstance(v, dict):
            return v.get("description", str(v))
        return str(v)

    @field_validator("options", mode='before')
    def validate_options(cls, v):
        if len(v) != 4:
            raise ValueError("MCQQuestion must have exactly 4 options")
        return v

class FillBlanksQuestion(BaseModel):
    question: str = Field(description="The question text with '___' for blank")
    answer: str = Field(description="The correct workd or phrase for the blank")

    @field_validator("question", mode='before')
    def clean_question(cls, v):
        if isinstance(v, dict):
            return v.get("description", str(v))
        return str(v)
