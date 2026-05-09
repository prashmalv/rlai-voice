from fastapi import APIRouter

router = APIRouter()

@router.get("/agents")
async def get_agents():
    return {"message": "List of agents"}

@router.post("/agents")
async def create_agent(agent: dict):
    return {"message": "Agent created", "agent": agent}

@router.put("/agents/{agent_id}")
async def update_agent(agent_id: int, agent: dict):
    return {"message": "Agent updated", "agent_id": agent_id, "agent": agent}

@router.delete("/agents/{agent_id}")
async def delete_agent(agent_id: int):
    return {"message": "Agent deleted", "agent_id": agent_id}