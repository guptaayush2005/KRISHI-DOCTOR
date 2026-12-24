"""Real-time WebSocket connection manager for KRISHI DOCTOR Live Expert Network.

Handles:
- Private consultation chat rooms (/ws/chat/{consultation_id})
- User/Expert live notification channels (/ws/notifications)
- Presence tracking, heartbeat monitoring, typing indicators, delivery/seen receipts
- Metrics for Admin Real-Time System Monitoring

Note for multi-worker deployments: swap the in-memory broadcast calls with a Redis Pub/Sub
adapter (REDIS_URL) when running >1 Uvicorn/Gunicorn worker process.
"""

import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self):
        # consultation_id -> list of (user_id, role, WebSocket)
        self.chat_rooms: dict[int, list[tuple[int, str, WebSocket]]] = defaultdict(list)
        # user_id -> list of (role, WebSocket)
        self.user_sockets: dict[int, list[tuple[str, WebSocket]]] = defaultdict(list)
        self.failed_deliveries: int = 0
        self.last_broadcast_at: str | None = None
        self._lock = asyncio.Lock()

    async def connect_chat(self, consultation_id: int, user_id: int, role: str, ws: WebSocket):
        await ws.accept()
        async with self._lock:
            self.chat_rooms[consultation_id].append((user_id, role, ws))

    async def disconnect_chat(self, consultation_id: int, ws: WebSocket):
        async with self._lock:
            room = self.chat_rooms.get(consultation_id, [])
            self.chat_rooms[consultation_id] = [item for item in room if item[2] is not ws]
            if not self.chat_rooms[consultation_id]:
                self.chat_rooms.pop(consultation_id, None)

    async def connect_notifications(self, user_id: int, role: str, ws: WebSocket):
        await ws.accept()
        async with self._lock:
            self.user_sockets[user_id].append((role, ws))

    async def disconnect_notifications(self, user_id: int, ws: WebSocket):
        async with self._lock:
            conns = self.user_sockets.get(user_id, [])
            self.user_sockets[user_id] = [item for item in conns if item[1] is not ws]
            if not self.user_sockets[user_id]:
                self.user_sockets.pop(user_id, None)

    async def broadcast_chat(self, consultation_id: int, payload: dict[str, Any], exclude_ws: WebSocket | None = None):
        room = list(self.chat_rooms.get(consultation_id, []))
        dead: list[WebSocket] = []
        for _uid, _role, ws in room:
            if exclude_ws is not None and ws is exclude_ws:
                continue
            try:
                await ws.send_json(payload)
                self.last_broadcast_at = datetime.now(timezone.utc).isoformat()
            except Exception:
                self.failed_deliveries += 1
                dead.append(ws)
        for ws in dead:
            await self.disconnect_chat(consultation_id, ws)

    async def notify_user(self, user_id: int | None, payload: dict[str, Any]):
        if not user_id:
            return
        conns = list(self.user_sockets.get(user_id, []))
        dead: list[WebSocket] = []
        for _role, ws in conns:
            try:
                await ws.send_json(payload)
                self.last_broadcast_at = datetime.now(timezone.utc).isoformat()
            except Exception:
                self.failed_deliveries += 1
                dead.append(ws)
        for ws in dead:
            await self.disconnect_notifications(user_id, ws)

    async def broadcast_experts(self, payload: dict[str, Any]):
        for uid, conns in list(self.user_sockets.items()):
            for role, ws in list(conns):
                if role in {"expert", "admin"}:
                    try:
                        await ws.send_json(payload)
                    except Exception:
                        self.failed_deliveries += 1
                        await self.disconnect_notifications(uid, ws)

    def get_metrics(self) -> dict[str, Any]:
        chat_conns = sum(len(v) for v in self.chat_rooms.values())
        notif_conns = sum(len(v) for v in self.user_sockets.values())
        online_expert_uids = {
            uid for uid, conns in self.user_sockets.items() if any(r == "expert" for r, _ in conns)
        }
        return {
            "websocket_status": "online",
            "active_chat_rooms": len(self.chat_rooms),
            "active_chat_connections": chat_conns,
            "active_notification_connections": notif_conns,
            "connected_users": len(self.user_sockets),
            "connected_expert_sockets": len(online_expert_uids),
            "failed_deliveries": self.failed_deliveries,
            "last_broadcast_at": self.last_broadcast_at,
        }


ws_manager = ConnectionManager()
