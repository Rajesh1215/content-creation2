from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from app.core.logger import service_logger

class FootageItem(BaseModel):
    id: str
    name: str
    path: Optional[str] = None  # Path to actual file
    placeholder: Optional[str] = None
    selected_path: Optional[str] = None  # User-selected path
    duration: Optional[float] = None
    locked: bool = False
    constraints: Optional[Dict[str, Any]] = None
    
    def get_actual_path(self) -> str:
        """Get the actual video path to use"""
        actual_path = self.selected_path or self.path
        service_logger.debug(f"📹 Footage '{self.name}' using path: {actual_path}")
        return actual_path

class Component(BaseModel):
    id: str
    name: str
    type: str = "component"
    settings: Dict[str, Any]
    footage: Dict[str, List[FootageItem]]
    operations: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = {}
    
    def log_structure(self):
        """Log component structure for debugging"""
        service_logger.info(f"📦 Component: {self.name} (ID: {self.id})")
        service_logger.info(f"  Static footage: {len(self.footage.get('static', []))} items")
        service_logger.info(f"  Dynamic slots: {len(self.footage.get('dynamic', []))} items")
        for item in self.footage.get('dynamic', []):
            status = "✅ Filled" if item.selected_path else "⏳ Empty"
            service_logger.info(f"    - {item.name}: {status}")