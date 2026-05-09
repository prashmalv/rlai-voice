from fastapi import FastAPI
from app.router import voice, agent

app = FastAPI()

app.include_router(voice.router)
app.include_router(agent.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the RLAI Voice API!"}