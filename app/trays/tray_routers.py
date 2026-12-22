import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.trays.schemas import TrayEvent, TrayEventResponse
from app.db import get_async_session
from app.trays.schemas import TrayEvent, TrayEventResponse, SensorEvent, SensorEventResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tray", tags=["Product Tracking"])


@router.post("/", response_model=TrayEventResponse)
async def receive_tray_event(
    event: TrayEvent,
    db: Annotated[AsyncSession, Depends(get_async_session)],
):
    logger.info(
        "TRAY | nfc=%s instance=%s order=%s status=%s time=%s",
        event.nfc_tag_id, event.instance_id, event.order_id,
        event.status, event.time.isoformat(),
    )

    # 1. NFC alapján megkeressük a tray_id-t
    result = await db.execute(
        text("SELECT tray_id FROM demo_trays WHERE nfc_tag_id = :nfc"),
        {"nfc": event.nfc_tag_id},
    )
    row = result.fetchone()

    # Ha nincs még ilyen tálca, felvesszük
    if row is None:
        insert_result = await db.execute(
            text("""
                INSERT INTO demo_trays (nfc_tag_id)
                VALUES (:nfc)
                RETURNING tray_id
            """),
            {"nfc": event.nfc_tag_id},
        )
        tray_id = insert_result.scalar_one()
    else:
        tray_id = row[0]

    # 2. Esemény mentése
    result = await db.execute(
    text("""
        INSERT INTO demo_tray_events
            (tray_id, nfc_tag_id, prod_id, asset_id, order_id, status, time)
        VALUES
            (:tray_id, :nfc_tag_id, :prod_id, :asset_id, :order_id, :status, :time)
        RETURNING event_id
    """),
    {
        "tray_id":    tray_id,
        "nfc_tag_id": event.nfc_tag_id,
        "prod_id":    event.instance_id,
        "order_id":   event.order_id,
        "status":     event.status,
        "asset_id":   event.asset_id,
        "time":       event.time.replace(tzinfo=None),
    },
)
    event_id = result.scalar_one()
    await db.commit()

    logger.info("DB | event_id=%s mentve tray_id=%s", event_id, tray_id)

    return TrayEventResponse(
        received=True,
        event_id=event_id,
        nfc_tag_id=event.nfc_tag_id,
        status=event.status,
    )


@router.post("/sensor/", response_model=SensorEventResponse)
async def receive_sensor_event(
    event: SensorEvent,
    db: Annotated[AsyncSession, Depends(get_async_session)],
):
    logger.info(
        "SENSOR | asset=%s value=%s time=%s",
        event.asset_id, event.value, event.time.isoformat(),
    )

    result = await db.execute(
        text("""
            INSERT INTO demo_sensor_events
                (asset_id, value, time)
            VALUES
                (:asset_id, :value, :time)
            RETURNING event_id
        """),
        {
            "asset_id": event.asset_id,
            "value":    event.value,
            "time":     event.time.replace(tzinfo=None),
        },
    )
    event_id = result.scalar_one()
    await db.commit()

    logger.info("DB | sensor event_id=%s mentve", event_id)

    return SensorEventResponse(
        received=True,
        event_id=event_id,
        asset_id=event.asset_id,
        value=event.value,
    )

