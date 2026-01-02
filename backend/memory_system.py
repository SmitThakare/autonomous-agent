"""
Memory System - Maintains context across interactions
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import deque


class MemorySystem:
    """Manages conversation memory and context"""
    
    def __init__(self, max_history: int = 20):
        self.conversation_history = deque(maxlen=max_history)
        self.session_context = {}
        self.user_profile = {}
        self.interaction_count = 0
    
    def add_message(self, role: str, content: str, metadata: Dict = None):
        """Add message to conversation history"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.conversation_history.append(message)
        self.interaction_count += 1
    
    def get_conversation_history(self, last_n: int = 10) -> List[Dict]:
        """Get recent conversation history"""
        history = list(self.conversation_history)
        return history[-last_n:]
    
    def get_context_summary(self) -> str:
        """Get summary of current context"""
        if not self.conversation_history:
            return "No prior conversation."
        
        recent = self.get_conversation_history(last_n=5)
        summary = f"Recent interactions ({len(recent)} messages):\n"
        
        for msg in recent:
            role = msg['role'].upper()
            content_preview = msg['content'][:100]
            summary += f"{role}: {content_preview}...\n"
        
        return summary
    
    def update_context(self, key: str, value: Any):
        """Update session context"""
        self.session_context[key] = value
    
    def get_context(self, key: str, default=None) -> Any:
        """Get context value"""
        return self.session_context.get(key, default)
    
    def clear_session(self):
        """Clear current session"""
        self.conversation_history.clear()
        self.session_context.clear()
        self.interaction_count = 0
    
    def export_memory(self) -> Dict:
        """Export memory state"""
        return {
            "conversation_history": list(self.conversation_history),
            "session_context": self.session_context,
            "interaction_count": self.interaction_count
        }
    
    def import_memory(self, memory_state: Dict):
        """Import memory state"""
        self.conversation_history = deque(
            memory_state.get("conversation_history", []),
            maxlen=20
        )
        self.session_context = memory_state.get("session_context", {})
        self.interaction_count = memory_state.get("interaction_count", 0)
