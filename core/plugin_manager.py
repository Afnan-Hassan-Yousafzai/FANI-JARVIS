import os
import importlib
import inspect
from typing import Dict, List
from core.interfaces.i_plugin import IPlugin

class PluginManager:
    """Dynamically loads and manages all AI tools/plugins."""

    def __init__(self, plugin_dir: str = "plugins"):
        self.plugin_dir = plugin_dir
        self.plugins: Dict[str, IPlugin] = {}

    def load_all_plugins(self):
        """Scans the plugin directory and loads valid IPlugin classes."""
        base_path = os.path.join(os.getcwd(), self.plugin_dir)
        
        # Traverse through all folders inside plugins/
        for root, dirs, files in os.walk(base_path):
            for file in files:
                if file.endswith(".py") and file != "__init__.py" and file != "base_plugin.py":
                    # Convert file path to module path (e.g., plugins.system_ops.time_tool)
                    rel_dir = os.path.relpath(root, os.getcwd())
                    module_name = f"{rel_dir.replace(os.sep, '.')}.{file[:-3]}"
                    
                    try:
                        module = importlib.import_module(module_name)
                        # Inspect the module to find IPlugin subclasses
                        for name, obj in inspect.getmembers(module, inspect.isclass):
                            if issubclass(obj, IPlugin) and obj is not IPlugin:
                                plugin_instance = obj()
                                self.plugins[plugin_instance.name] = plugin_instance
                                print(f"[System] Plugin Loaded: {plugin_instance.name}")
                    except Exception as e:
                        print(f"[Error] Failed to load plugin {module_name}: {e}")

    def get_tools_for_llm(self) -> List[dict]:
        """Returns the schemas of all loaded tools so the LLM knows what it can do."""
        return [plugin.schema for plugin in self.plugins.values()]

    async def execute_tool(self, tool_name: str, **kwargs) -> str:
        """Executes a specific tool by name."""
        if tool_name in self.plugins:
            return await self.plugins[tool_name].execute(**kwargs)
        return f"Error: Tool '{tool_name}' not found."