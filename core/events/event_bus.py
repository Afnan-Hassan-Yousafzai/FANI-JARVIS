import asyncio
from typing import Callable, Dict, List, Any

class EventBus:
    """Central message broker for Fani Jarvis"""
    
    def __init__(self):
        # Dictionary to store event types and their listener functions
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, callback: Callable):
        """Register a function to listen for a specific event."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    async def publish(self, event_type: str, data: Any = None):
        """Broadcast an event to all listening functions asynchronously."""
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                # Automatically handle both async and sync callbacks
                if asyncio.iscoroutinefunction(callback):
                    await callback(data)
                else:
                    callback(data)

# Global singleton instance taake poori app ek hi bus use kare
system_bus = EventBus()