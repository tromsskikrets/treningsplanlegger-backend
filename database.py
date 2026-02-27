from sqlalchemy import StaticPool, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from environment import TEST, DB_HOST, DB_PORT, DB_PASSWORD

if TEST:
    SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={
                           "check_same_thread": False}, poolclass=StaticPool, echo=False)
else:
    SQLALCHEMY_DATABASE_URL = f'postgresql+psycopg://postgres:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}'
    engine = create_engine(SQLALCHEMY_DATABASE_URL,
                           echo=False,
                           pool_pre_ping=True,
                           pool_size=30,  # Increase the pool size
                           max_overflow=40,  # Increase the overflow limit
                           pool_timeout=30,  # The time a connection can wait in the pool
                           pool_recycle=5 * 60,  # Recycle connections after 5 minutes
                           )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
