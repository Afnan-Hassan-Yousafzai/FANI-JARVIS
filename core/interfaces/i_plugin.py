from abc import ABC, abstractmethod
from typing import Dict, Any

class IPlugin(ABC):
    """Abstract Base Class for all Fani Jarvis Tools/Plugins"""

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool ka unique naam (e.g., 'open_app')"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Yeh tool kya karta hai? (AI yeh parh kar decide karega tool kab use karna hai)"""
        pass

    @property
    @abstractmethod
    def schema(self) -> Dict[str, Any]:
        """Expected JSON schema for tool arguments"""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> str:
        """Actual logic jo run hogi"""
        pass