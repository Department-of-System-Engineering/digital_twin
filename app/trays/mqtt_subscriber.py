import asyncio
import json
import logging
from datetime import datetime

import aiomqtt
from sqlalchemy import text

from app.db import AsyncSessionLocal

logger = logging.getLogger(__name__)

from app.settings import settings

MQTT_HOST     = settings.MQTT_HOST
MQTT_PORT     = settings.MQTT_PORT
MQTT_USERNAME = settings.MQTT_USERNAME
MQTT_PASSWORD = settings.MQTT_PASSWORD.get_secret_value()

TOPICS = [
    "festo/prod_trck/prep/read",
    "festo/prod_trck/assmbly1/read",
    "festo/prod_trck/assmbly2/read",
    "festo/prod_trck/qc/read",
]


async def save_event(payload: dict, status: str):
    nfc_tag_id  = payload.get("nfc_tag_id")
    instance_id = payload.get("instance_id")
    order_id    = payload.get("order_id")
    time_str    = payload.get("time", datetime.now().isoformat())

    if not nfc_tag_id or not instance_id or not order_id:
        logger.warning("Hiányos payload, kihagyva: %s", payload)
        return

    try:
        time = datetime.fromisoformat(time_str.replace("Z", ""))
    except Exception:
        time = datetime.now()

    async with AsyncSessionLocal() as db:
        # Tálca felvétele ha új
        await db.execute(
            text("""
                INSERT INTO demo_trays (nfc_tag_id)
                VALUES (:nfc)
                ON CONFLICT (nfc_tag_id) DO NOTHING
            """),
            {"nfc": nfc_tag_id},
        )

        # tray_id lekérése
        result = await db.execute(
            text("SELECT tray_id FROM demo_trays WHERE nfc_tag_id = :nfc"),
            {"nfc": nfc_tag_id},
        )
        tray_id = result.scalar_one()

        # Esemény mentése
        await db.execute(
            text("""
                INSERT INTO demo_tray_events
                    (tray_id, prod_id, asset_id, order_id, status, time)
                VALUES
                    (:tray_id, :prod_id, 0, :order_id, :status, :time)
            """),
            {
                "tray_id":  tray_id,
                "prod_id":  instance_id,
                "order_id": order_id,
                "status":   status,
                "time":     time,
            },
        )
        await db.commit()
        logger.info("MQTT | nfc=%s status=%s mentve", nfc_tag_id, status)


async def mqtt_loop():
    logger.info("MQTT subscriber indul: %s:%s", MQTT_HOST, MQTT_PORT)
    async with aiomqtt.Client(
        hostname=MQTT_HOST,
        port=MQTT_PORT,
        username=MQTT_USERNAME,
        password=MQTT_PASSWORD,
    ) as client:
        for topic in TOPICS:
            await client.subscribe(topic)
            logger.info("Feliratkozva: %s", topic)

        async for message in client.messages:
            topic = str(message.topic)
            try:
                payload = json.loads(message.payload.decode())
            except Exception:
                continue

            status = "arrived" if topic.endswith("/read") else "departed"
            await save_event(payload, status)
            