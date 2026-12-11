"""Model data (Pydantic) untuk pertukaran JSON API."""
from typing import Dict, Literal, Optional

from pydantic import BaseModel, Field


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=255)
    password: str = Field(min_length=6, max_length=100)


class LoginIn(BaseModel):
    email: str
    password: str


class ProfileIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    nim: Optional[str] = Field(default=None, max_length=20)
    semester: Optional[int] = Field(default=None, ge=1, le=14)
    university: Optional[str] = Field(default=None, max_length=120)
    bio: Optional[str] = Field(default=None, max_length=500)


class AssessmentIn(BaseModel):
    academic: Dict[str, float]          # kode mata kuliah -> nilai 0..100
    answers: Dict[int, int]             # id pertanyaan -> Likert 1..5


class ChooseIn(BaseModel):
    profession_id: int


class RoleIn(BaseModel):
    role: Literal["STUDENT", "ADMIN"]


class ProfessionIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""
    targets: Dict[str, int]
    weights: Dict[str, float]


class QuestionIn(BaseModel):
    text: str = Field(min_length=5, max_length=300)
    skill: str


class ActivityIn(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    type: str = Field(max_length=40)
    skill: str
