from pydantic import BaseModel
from typing import Any, List
# -------- request/response models --------
class Question(BaseModel):
    Name: str
    Description: str
    Correct_Answer: str
    Level: str
    Option_1: str
    Option_2: str
    Option_3: str
    Option_4: str

class Validation(BaseModel):
    Check: str
    Explanation: str
    Outcome: str

class ValidationRequest(BaseModel):
    input: List[Question]
    validation: List[Validation]