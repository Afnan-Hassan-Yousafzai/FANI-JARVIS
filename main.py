import asyncio
from core.plugin_manager import PluginManager

async def main():
    print("Initializing FANI JARVIS Core...\n")
    
    # 1. Initialize and Load Plugins
    plugin_manager = PluginManager()
    plugin_manager.load_all_plugins()
    
    print("\n--- Available Tools for AI ---")
    tools_schema = plugin_manager.get_tools_for_llm()
    for tool in tools_schema:
        print(f"Tool Name: {tool['function']['name']}")
        print(f"Description: {tool['function']['description']}\n")

    # 2. Simulate AI deciding to call a tool
    print("--- Executing Tool (Simulation) ---")
    result = await plugin_manager.execute_tool("get_current_time")
    print(f"Tool Result: {result}")

if __name__ == "__main__":
    asyncio.run(main())