from pydantic import BaseModel
from typing import List

class Message(BaseModel):
    role: str
    content: str

class ChatIn(BaseModel):
    messages: List[Message]
    agent: str
