#!/bin/bash
pip install -r requirements.txt
gunicorn --bind=0.0.0.0:8000 --workers=2 --timeout=120 server:app
