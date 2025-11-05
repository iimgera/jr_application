import hashlib

from fastapi import Depends, APIRouter, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.responses import HTMLResponse
from src.apps.application.models import TemplateTypeEnum, GeneratedDocument
from src.apps.generate_document.generate_document_service import GenerateDocumentService, SignedDocumentService
from src.apps.generate_document.schema import GeneratedDocumentResponse, GeneratedDocumentRequest, CreateSignedDocumentSchema
from src.dependencies.database import get_db


generate_doc_router = APIRouter()

@generate_doc_router.post("/public/generate_document", response_model=GeneratedDocumentResponse, tags=["Public API"])
async def generate_document(
        request: GeneratedDocumentRequest,
        db: AsyncSession = Depends(get_db)
):
    service = GenerateDocumentService(db)
    generate_doc = await service.generate_document(
        request.application_uuid,
        request.template_type,
        request.data)
    return generate_doc


@generate_doc_router.get("/public/generate_document/hash", tags=["Public API"])
async def generate_document_hash(
        uuid: str,
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(GeneratedDocument).where(GeneratedDocument.uuid == uuid))
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if not document.final_html:
        raise HTTPException(status_code=400, detail="Document HTML is empty")

    html_bytes = document.final_html.encode("utf-8")
    hash_hex = hashlib.sha256(html_bytes).hexdigest()

    return {"uuid": uuid, "hash": hash_hex}


@generate_doc_router.post("/private/create_signed_document", tags=["Private API"])
async def create_signed_document(request: CreateSignedDocumentSchema, db: AsyncSession = Depends(get_db)):
    service = SignedDocumentService(db)
    return await service.create_signed_document(request)


@generate_doc_router.get("/public/get_generated_document_sign/{uuid}", response_model=dict, tags=["Public API"])
async def get_generated_document_sign(uuid: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(GeneratedDocument)
        .where(GeneratedDocument.uuid == uuid)
        .options(selectinload(GeneratedDocument.signed_document)))
    doc: GeneratedDocument = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    response = {
        "uuid": doc.uuid,
        "template_type": doc.template_type.name,
        "sign": doc.sign
    }
    return response

# For RabbitMQ

# import asyncio
# import json
# import uuid
# from fastapi import HTTPException
# from fastapi.responses import JSONResponse
# from aio_pika import Message, DeliveryMode, RobustChannel
# from typing import Dict
#
# import aio_pika
# from aio_pika.abc import AbstractRobustConnection
# from src.core.config import settings
# from typing import Optional
#
#
# RABBITMQ_URL = settings.RABBITMQ_URL
# _conn: Optional[AbstractRobustConnection] = None
#
# async def get_connection() -> AbstractRobustConnection:
#     global _conn
#     if _conn is None or _conn.is_closed:
#         _conn = await aio_pika.connect_robust(RABBITMQ_URL)
#     return _conn
#
#
# async def get_channel() -> RobustChannel:
#     """
#     Возвращает RobustChannel для публикации.
#     RobustChannel позволяет безопасно использовать default_exchange и устойчив к разрывам соединения.
#     """
#     conn = await get_connection()  # возвращает RobustConnection
#     channel: RobustChannel = await conn.channel()  # создаём robust channel
#     await channel.set_qos(prefetch_count=10)  # ограничиваем количество одновременно обрабатываемых сообщений
#     return channel
#
# RPC_TIMEOUT = 15.0
#
# async def send_rpc_and_wait(payload: Dict, queue_name: str = "integration", timeout: float = RPC_TIMEOUT) -> Dict:
#     """
#     Отправляет RPC-запрос в очередь queue_name и ждёт ответа (по correlation_id) в эксклюзивной временной очереди.
#     Возвращает распарсенный JSON-ответ (dict) или выбрасывает исключение.
#     """
#     channel = await get_channel()
#
#     # создаём временную эксклюзивную очередь для ответа
#     callback_queue = await channel.declare_queue(exclusive=True)
#
#     corr_id = str(uuid.uuid4())
#     body = json.dumps(payload).encode()
#
#     loop = asyncio.get_event_loop()
#     future: asyncio.Future = loop.create_future()
#
#     async def on_response(message):
#         # Убедимся, что correlation_id совпадает
#         try:
#             if message.correlation_id == corr_id:
#                 data = message.body.decode()
#                 try:
#                     parsed = json.loads(data)
#                 except Exception as e:
#                     future.set_exception(ValueError(f"invalid json in response: {e}"))
#                 else:
#                     if not future.done():
#                         future.set_result(parsed)
#                 await message.ack()
#         except Exception:
#             # в случае ошибок работы с сообщением, ack не ставим (или ставим в зависимости от логики)
#             try:
#                 await message.nack(requeue=False)
#             except Exception:
#                 pass
#
#     # подписываемся на временную очередь
#     await callback_queue.consume(on_response)
#
#     # публикуем запрос в указанную очередь
#     await channel.default_exchange.publish(
#         Message(
#             body,
#             content_type="application/json",
#             correlation_id=corr_id,
#             reply_to=callback_queue.name,
#             delivery_mode=DeliveryMode.PERSISTENT,
#         ),
#         routing_key=queue_name,
#     )
#
#     try:
#         result = await asyncio.wait_for(future, timeout=timeout)
#         return result
#     except asyncio.TimeoutError:
#         raise TimeoutError("Timeout waiting for integration response")
#     finally:
#         # пытаемся удалить временную очередь и закрыть канал — аккуратно
#         try:
#             await callback_queue.delete(if_unused=False, if_empty=False)
#         except Exception:
#             pass
#         # НЕ закрываем канал/соединение глобально, чтобы не рождать лишние аллокации
#
# @generate_doc_router.post("/get_all_info", response_model=dict)
# async def get_all_info(payload: dict = Body(...)):
#     """
#     Пример использования: отправляем RPC-запрос и ждём агрегированных данных от integration.
#     """
#     pin = payload.get("pin")
#     if not pin:
#         raise HTTPException(status_code=400, detail="Missing 'pin' in request")
#
#     try:
#         # Здесь мы делаем RPC и ждём ответа (синхронно для клиентского запроса)
#         result = await send_rpc_and_wait({"pin": pin}, queue_name="integration", timeout=10.0)
#     except TimeoutError as e:
#         raise HTTPException(status_code=504, detail=str(e))
#     except Exception as e:
#         raise HTTPException(status_code=502, detail=f"Ошибка при запросе к integration: {e}")
#
#     return JSONResponse(status_code=200, content=result)