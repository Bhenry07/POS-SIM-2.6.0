from collections import deque
from typing import Deque, Dict, Any, Set
import asyncio

class AppState:
    def __init__(self, retention: int = 5000):
        self.history: Deque[Dict[str, Any]] = deque(maxlen=retention)
        self.ws_clients: Set[Any] = set()
        self.lock = asyncio.Lock()
        self.txn_counter: int = 0
        self.terminal_counter: int = 0  # For cycling through terminals sequentially

    async def next_txn_number(self) -> int:
        async with self.lock:
            self.txn_counter += 1
            return self.txn_counter

    async def next_terminal_index(self, terminal_count: int) -> int:
        """Get the next terminal index for sequential cycling"""
        async with self.lock:
            current_index = self.terminal_counter % terminal_count
            self.terminal_counter += 1
            return current_index

state = AppState()
