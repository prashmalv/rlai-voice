from pydantic import BaseModel

class AgentConfig(BaseModel):
    agent_id: str
    name: str
    skills: list[str]
    availability: bool
    max_calls: int

    class Config:
        orm_mode = True