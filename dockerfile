FROM python

WORKDIR /backend

COPY . .

RUN pip install --no-cache-dir -r requirements.txt

CMD alembic upgrade head && uvicorn main:app --reload --host 0.0.0.0 --port $BACKEND_INTERNAL_PORT
