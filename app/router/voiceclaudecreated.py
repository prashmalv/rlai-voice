from fastapi import APIRouter

router = APIRouter()

@router.post("/call/inbound")
async def handle_inbound_call(call_data: dict):
    """
    Handle inbound call data.
    """
    # Process inbound call data
    return {"message": "Inbound call processed", "data": call_data}

@router.post("/call/outbound")
async def handle_outbound_call(call_data: dict):
    """
    Handle outbound call data.
    """
    # Process outbound call data
    return {"message": "Outbound call processed", "data": call_data}