from fastapi import APIRouter, status, HTTPException, Query
from app.schemas import Expense, ExpenseCreate, ExpenseUpdate
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/expenses", tags=["expenses"])
# Temporary in-memory storage: each expense is kept under its ID.
expenses: dict[int, Expense] = {}
next_expense_id = 1

@router.post("", response_model=Expense, status_code=status.HTTP_201_CREATED)
def create_expense(payload: ExpenseCreate) -> Expense:
    global next_expense_id

    expense = Expense(id=next_expense_id, **payload.model_dump())
    expenses[expense.id] = expense
    next_expense_id += 1
    logger.info("Created expense id=%s", expense.id)

    return expense

@router.get("", response_model=list[Expense])
def get_expenses() -> list[Expense]:
    return list(expenses.values())

@router.get("/filter", response_model=list[Expense])
def filter_expenses(category: str = Query(min_length=1, max_length=50)) -> list[Expense]:
    requested_category = category.strip().casefold()

    return [
        expense
        for expense in expenses.values()
        if expense.category.strip().casefold() == requested_category
    ]

@router.get("/total")
def get_total() -> dict[str, float | int]:
    total = sum(expense.amount for expense in expenses.values())

    return {
        "total": round(total, 2),
        "count": len(expenses),
    }

@router.get("/{expense_id}", response_model=Expense)
def get_expense(expense_id: int) -> Expense:
    expense = expenses.get(expense_id)

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    return expense

@router.put("/{expense_id}", response_model=Expense)
def update_expense(expense_id: int, payload: ExpenseUpdate) -> Expense:
    expense = expenses.get(expense_id)

    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")

    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    updated_expense = expense.model_copy(update=changes)
    expenses[expense_id] = updated_expense
    logger.info("Updated expense id=%s", expense_id)

    return updated_expense

@router.delete("/{expense_id}")
def delete_expense(expense_id: int) -> dict[str, str]:
    deleted_expense = expenses.pop(expense_id, None)
    logger.info("Deleted expense id=%s", expense_id)

    if deleted_expense is None:
        logger.info("Deleted expense id=%s", expense_id)
        raise HTTPException(status_code=404, detail="Expense not found")
        
    return {"message": f"Expense {expense_id} deleted"}

