FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY import_data.py Data.json MARCONE_FRANCESCO_20251206.py ./
CMD ["sh", "-c", "python import_data.py && exec python MARCONE_FRANCESCO_20251206.py"]
