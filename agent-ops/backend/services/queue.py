"""异步任务队列——优先级排序、并发控制"""
import asyncio
from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass(order=True)
class QueueItem:
    priority: int
    task_id: str = field(compare=False)
    title: str = field(compare=False)
    description: str = field(compare=False)
    max_retries: int = field(compare=False, default=2)


class TaskQueue:
    """基于 asyncio 的优先级任务队列"""

    def __init__(self, max_size: int = 100):
        self._queue: deque[QueueItem] = deque()
        self._max_size = max_size
        self._running = False
        self._handler: Optional[Callable] = None
        self._active_tasks: set[str] = set()

    def set_handler(self, handler: Callable):
        self._handler = handler

    def enqueue(self, item: QueueItem) -> bool:
        if len(self._queue) >= self._max_size:
            return False
        # 优先级高的排前面（值越小越优先）
        inserted = False
        for i, existing in enumerate(self._queue):
            if item.priority < existing.priority:
                self._queue.insert(i, item)
                inserted = True
                break
        if not inserted:
            self._queue.append(item)
        return True

    def dequeue(self) -> Optional[QueueItem]:
        if self._queue:
            return self._queue.popleft()
        return None

    @property
    def size(self) -> int:
        return len(self._queue)

    @property
    def pending(self) -> list[dict]:
        return [
            {
                "task_id": item.task_id,
                "title": item.title,
                "priority": item.priority,
            }
            for item in self._queue
        ]

    async def start(self):
        self._running = True
        while self._running:
            item = self.dequeue()
            if item and self._handler:
                self._active_tasks.add(item.task_id)
                try:
                    await self._handler(item)
                finally:
                    self._active_tasks.discard(item.task_id)
            await asyncio.sleep(0.5)

    def stop(self):
        self._running = False
