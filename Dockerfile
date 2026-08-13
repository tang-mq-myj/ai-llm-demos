FROM python:3.11-slim

WORKDIR /app

COPY 01_链表.py .

CMD ["python", "01_链表.py"]
