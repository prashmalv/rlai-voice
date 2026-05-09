from fastapi import APIRouter, Request
from fastapi.responses import XMLResponse
from app.services.pipeline import create_voice_agent
from twilio.rest import Client

router = APIRouter()

@router.post("/voice/inbound")
async def inbound_call(request: Request):
    form = await request.form()
    call_sid = form.get("CallSid")

    # Start Pipecat agent
    agent = await create_voice_agent(call_sid)
    agent.start()

    # Return TwiML to start media stream
    twiml = f"""
    <Response>
        <Start>
            <Stream url="wss://yourdomain.com/voice/stream/{call_sid}" />
        </Start>
        <Say>Hello, this is RLAI AI Voice Agent. How can I help you today?</Say>
    </Response>
    """
    return XMLResponse(content=twiml)



@router.post("/voice/outbound")
async def outbound_call(phone: str):
    client = Client("TWILIO_SID", "TWILIO_AUTH")

    call = client.calls.create(
        to=phone,
        from_="YOUR_TWILIO_NUMBER",
        url="https://yourdomain.com/voice/inbound"
    )

    return {"status": "initiated", "call_sid": call.sid}
