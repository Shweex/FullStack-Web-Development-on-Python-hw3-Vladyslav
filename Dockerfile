FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY index.html message.html error.html ./
COPY static ./static
COPY templates ./templates

# storage/data.json is created at runtime; mount host volume over ./storage for persistence
RUN mkdir -p storage && echo {} > storage/data.json

EXPOSE 3000

CMD ["python", "main.py"]
