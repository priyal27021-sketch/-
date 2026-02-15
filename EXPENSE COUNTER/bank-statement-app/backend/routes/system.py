from fastapi import APIRouter, HTTPException
from database import clear_db
import logging

router = APIRouter(
    prefix="/system",
    tags=["System"]
)

logger = logging.getLogger(__name__)

@router.delete("/clear")
async def clear_database():
    try:
        clear_db()
        return {"message": "Database cleared successfully"}
    except Exception as e:
        logger.error(f"Error clearing database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to clear database: {str(e)}")
