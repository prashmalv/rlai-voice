from pipecat.pipeline import Pipeline
from pipecat.transports.twilio_media_stream import TwilioMediaStream
from pipecat.llms.openai_llm import OpenAILLM
from pipecat.voice.azure_tts import AzureTTS
from pipecat.stt.deepgram_stt import DeepgramSTT

async def create_voice_agent(call_sid: str):
    pipeline = Pipeline()

    transport = TwilioMediaStream(call_sid=call_sid)
    stt = DeepgramSTT(api_key="YOUR_DEEPGRAM_KEY")
    llm = OpenAILLM(api_key="YOUR_OPENAI_KEY", model="gpt-4o-mini")
    tts = AzureTTS(api_key="YOUR_AZURE_TTS_KEY", region="YOUR_REGION")

    pipeline.add_transport(transport)
    pipeline.add_transcriber(stt)
    pipeline.add_llm(llm)
    pipeline.add_synthesizer(tts)

    return pipeline
