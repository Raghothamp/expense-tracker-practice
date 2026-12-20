from fastapi import FastAPI
import logging

from app.routes.expenses import router as expenses_router
logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Personal Expense Tracker API")
app.include_router(expenses_router)

@app.get("/")
def home():
    return {"message": "Expense Tracker API is running"}
