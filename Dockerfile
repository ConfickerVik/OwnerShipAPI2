FROM python:3.10-slim

COPY requirements.txt .
RUN apt-get update && apt-get install -y libgl1-mesa-dev libxext-dev libxrender-dev libxi-dev libglib2.0-0 && apt-get clean && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*
RUN pip3 install --upgrade pip -r requirements.txt
RUN pip install keras==3.5.0
COPY . .
EXPOSE 5005
CMD ["uvicorn", "--workers", "4", "API:app", "--host", "0.0.0.0", "--port", "5000"]