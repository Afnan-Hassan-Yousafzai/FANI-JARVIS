import datetime
import asyncio
from core.interfaces.i_plugin import IPlugin

class TimePlugin(IPlugin):
    @property
    def name(self) -> str:
        return "get_current_time"

    @property
    def description(self) -> str:
        return "Fetches the current system date and time. Use this when the user asks 'what time is it' or 'what is today's date'."

    @property
    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {}, # Is function ko koi argument nahi chahiye
                    "required": []
                }
            }
        }

    async def execute(self, **kwargs) -> str:
        now = datetime.datetime.now()
        # Simulated small delay to mimic async operations
        await asyncio.sleep(0.1) 
        return f"System Date & Time: {now.strftime('%Y-%m-%d %I:%M:%S %p')}"