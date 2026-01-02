"""
Autonomous Agent - Compatible with old Gemini API
"""

import google.generativeai as genai
import json
from typing import Dict, Any, List
from memory_system import MemorySystem
from tool_system import ToolSystem


class AutonomousAgent:
    """Autonomous agent"""
    
    TOPICS = [
        "customer_information",
        "billing_inquiries", 
        "events_scheduling",
        "documents_references",
        "general"
    ]
    
    def __init__(self, api_key: str, storage_manager):
        genai.configure(api_key=api_key)
        self.memory = MemorySystem(max_history=20)
        self.tools = ToolSystem(storage_manager, self.memory)
        print("✅ Agent initialized")
    
    def process_message(self, user_message: str) -> Dict[str, Any]:
        """Process message"""
        self.memory.add_message("user", user_message)
        
        try:
            extracted = self._extract_information(user_message)
            
            if sum(len(items) for items in extracted.values()) == 0:
                response = {
                    "message": "Hello! Tell me about contacts, invoices, meetings, or documents.",
                    "action": "conversation"
                }
            else:
                response = self._handle_extraction(user_message, extracted)
            
            self.memory.add_message("agent", response["message"])
            return response
            
        except Exception as e:
            print(f"Error: {e}")
            return {
                "message": "I can help organize information. Tell me about contacts, invoices, or events!",
                "action": "error"
            }
    
    def _extract_information(self, text: str) -> Dict[str, List[Dict]]:
        """Extract info"""
        try:
            prompt = f"""Extract from this text:
            
Text: {text}

Return JSON:
{{
  "customer_information": [list of contacts with name/email/phone],
  "billing_inquiries": [list of invoices with number/amount],
  "events_scheduling": [list of meetings with date/time],
  "documents_references": [list of documents],
  "general": [other items]
}}"""

            response = genai.generate_text(prompt=prompt)
            result = response.result or "{}"
            
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            
            data = json.loads(result.strip())
            return data if isinstance(data, dict) else {t: [] for t in self.TOPICS}
            
        except Exception as e:
            print(f"Extract error: {e}")
            # Manual extraction fallback
            data = {t: [] for t in self.TOPICS}
            text_lower = text.lower()
            
            if "@" in text or "phone" in text_lower or "email" in text_lower:
                data["customer_information"] = [{"text": text}]
            if "$" in text or "invoice" in text_lower or "payment" in text_lower:
                data["billing_inquiries"] = [{"text": text}]
            if "meeting" in text_lower or "schedule" in text_lower:
                data["events_scheduling"] = [{"text": text}]
            if "report" in text_lower or "document" in text_lower:
                data["documents_references"] = [{"text": text}]
                
            return data
    
    def _handle_extraction(self, message: str, extracted: Dict) -> Dict[str, Any]:
        """Store extracted data"""
        stored = []
        
        for topic, items in extracted.items():
            if not items:
                continue
                
            for item in items:
                result = self.tools.execute_tool(
                    "store_information",
                    topic=topic,
                    data=item,
                    summary=f"From: {message[:50]}"
                )
                
                if result["success"]:
                    stored.append({"topic": topic, "preview": str(item)[:100]})
        
        counts = {}
        for item in stored:
            counts[item["topic"]] = counts.get(item["topic"], 0) + 1
        
        msg = f"✅ Stored {len(stored)} items:\n"
        for topic, count in counts.items():
            msg += f"• {topic.replace('_', ' ').title()}: {count}\n"
        
        return {
            "message": msg,
            "action": "extraction",
            "stored_items": stored
        }
    
    def get_memory_state(self) -> Dict:
        return self.memory.export_memory()
    
    def load_memory_state(self, state: Dict):
        self.memory.import_memory(state)
