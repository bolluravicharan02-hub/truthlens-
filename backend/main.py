"""Entrypoint so `uvicorn main:app --reload` works from the backend folder."""

from app.main import app

__all__ = ["app"]
