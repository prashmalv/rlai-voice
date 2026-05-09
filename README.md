# rlaivoice

## Overview
rlaivoice is a FastAPI application designed to handle voice interactions through inbound and outbound calls. It integrates various services including speech-to-text, text-to-speech, and language model processing, while also providing CRM integration.

## Project Structure
```
rlaivoice/
├── app/
│   ├── __init__.py
│   ├── main.py                # Entry point for the FastAPI application
│   ├── config.py              # Configuration settings for Twilio, AI keys, and environment variables
│   ├── router/
│   │   ├── __init__.py
│   │   ├── voice.py           # APIs for handling voice interactions
│   │   └── agent.py           # Agent pipelines and logic
│   ├── services/
│   │   ├── __init__.py
│   │   ├── pipeline.py        # Pipecat voice processing pipeline
│   │   ├── stt_service.py     # Speech-to-text functionality
│   │   ├── tts_service.py     # Text-to-speech functionality
│   │   ├── llm_service.py     # Language model processing
│   │   └── crm_service.py     # CRM integration (Salesforce/Zoho)
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── logger.py          # Logging utilities
│   │   └── events.py          # Event handling
│   └── models/
│       ├── __init__.py
│       └── agent_config.py    # Configuration model for agents
├── requirements.txt            # Project dependencies
├── Dockerfile                  # Docker image build instructions
└── README.md                   # Project documentation
```

## Installation
To install the required dependencies, run:
```
pip install -r requirements.txt
```

## Running the Application
To start the FastAPI server, execute:
```
uvicorn app.main:app --reload
```

## API Documentation
The API documentation can be accessed at `http://localhost:8000/docs` once the server is running.

## Contributing
Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.