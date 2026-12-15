FROM python:3.12-alpine

WORKDIR /app
COPY bridge.py /app/bridge.py

ENTRYPOINT ["python3", "-u", "/app/bridge.py"]
