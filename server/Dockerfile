FROM python:3.12-slim
WORKDIR /app

# requirements first so docker caches this step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY campuspool ./campuspool

# dont run as root. appuser needs to own data/ or it cant make the database
RUN useradd --create-home appuser && mkdir /app/data && chown appuser /app/data
USER appuser

EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "campuspool:create_app()"]
