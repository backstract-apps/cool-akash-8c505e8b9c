

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-8918f24e271a40e2956ac4cef8b83a5a-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4MzY1ODgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhMjIxLWQyMDEtNzAxZS05Yjk3LTVlNjc1MWUwOGQ4ZiJdfSwicnciOnsibnMiOlsiMDE5ZWEyMjEtZDIwMS03MDFlLTliOTctNWU2NzUxZTA4ZDhmIl19fSwicmlkIjoiYzhhYjZmMzktOTI1Mi00ZTEwLWIyNjAtM2RhY2IxMzc4YmJlIn0.wWZNMeNgT09oQUi4Ln_GYykn3PZ-0pFmMXa6KB3z040pznMVWgQ5D9R2538SrVyi7eq2fc0UoP3B3piYXsOOAg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

