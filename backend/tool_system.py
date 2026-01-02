"""
Tool System - Defines tools the agent can use
"""

from typing import Dict, Any, List, Callable
import json


class Tool:
    """Base tool class"""
    
    def __init__(self, name: str, description: str, parameters: Dict, function: Callable):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.function = function
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool"""
        try:
            result = self.function(**kwargs)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}


class ToolSystem:
    """Manages available tools"""
    
    def __init__(self, storage_manager, memory_system):
        self.storage = storage_manager
        self.memory = memory_system
        self.tools = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register default tools"""
        
        self.register_tool(Tool(
            name="store_information",
            description="Store extracted information",
            parameters={"topic": "str", "data": "dict", "summary": "str"},
            function=self._store_information
        ))
        
        self.register_tool(Tool(
            name="retrieve_information",
            description="Retrieve stored information",
            parameters={"topic": "str", "limit": "int"},
            function=self._retrieve_information
        ))
    
    def _store_information(self, topic: str, data: Dict, summary: str = "") -> str:
        """Store information"""
        storage_uri = self.storage.store_object(topic, {
            "content": data,
            "summary": summary
        })
        self.memory.update_context("last_stored_topic", topic)
        return f"Stored in {topic}: {storage_uri}"
    
    def _retrieve_information(self, topic: str, limit: int = 5) -> List[Dict]:
        """Retrieve information"""
        return self.storage.retrieve_objects(topic, limit)
    
    def register_tool(self, tool: Tool):
        """Register a new tool"""
        self.tools[tool.name] = tool
    
    def execute_tool(self, name: str, **kwargs) -> Dict:
        """Execute a tool"""
        tool = self.tools.get(name)
        if not tool:
            return {"success": False, "error": f"Tool '{name}' not found"}
        return tool.execute(**kwargs)
