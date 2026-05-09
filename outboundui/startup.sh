#!/bin/bash
cd /home/site/wwwroot
pip install -r requirements.txt --quiet
gunicorn --bind=0.0.0.0:8000 app:app
