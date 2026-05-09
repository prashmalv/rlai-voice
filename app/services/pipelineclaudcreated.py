from fastapi import APIRouter

router = APIRouter()

class VoicePipeline:
    def __init__(self):
        self.steps = []

    def add_step(self, step):
        self.steps.append(step)

    def run(self, input_data):
        output_data = input_data
        for step in self.steps:
            output_data = step(output_data)
        return output_data

def example_step(data):
    # Example processing step
    return data.upper()  # Just an example transformation

pipeline = VoicePipeline()
pipeline.add_step(example_step)

@router.post("/process-voice/")
async def process_voice(input_data: str):
    result = pipeline.run(input_data)
    return {"processed_data": result}