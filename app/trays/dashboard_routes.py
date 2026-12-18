from fastapi import APIRouter, Depends

from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_async_session

from app.dashboard.service import list_products
from app.dashboard.schemas import ProductOut

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("products", response_model=list[ProductOut])
async def products(session: AsyncSession = Depends(get_async_session)):
    return await list_products(session)


