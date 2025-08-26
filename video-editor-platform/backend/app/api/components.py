from fastapi import APIRouter, HTTPException
from typing import List
from app.core.logger import api_logger
import json
import os

router = APIRouter()

@router.get("/")
async def list_components():
    """List all available components"""
    api_logger.info("📋 Fetching component list...")
    
    components_dir = "app/storage/components"
    components = []
    
    if not os.path.exists(components_dir):
        os.makedirs(components_dir, exist_ok=True)
        api_logger.warning(f"Components directory created: {components_dir}")
    
    for file in os.listdir(components_dir):
        if file.endswith('.json'):
            component_path = os.path.join(components_dir, file)
            try:
                with open(component_path, 'r') as f:
                    component_data = json.load(f)
                    components.append({
                        "id": component_data.get("id"),
                        "name": component_data.get("name"),
                        "type": component_data.get("type"),
                        "static_count": len(component_data.get("footage", {}).get("static", [])),
                        "dynamic_count": len(component_data.get("footage", {}).get("dynamic", []))
                    })
                    api_logger.debug(f"  Found component: {component_data.get('name')}")
            except Exception as e:
                api_logger.error(f"  Error reading {file}: {str(e)}")
    
    api_logger.info(f"✅ Found {len(components)} components")
    return {"components": components}

@router.get("/{component_id}")
async def get_component(component_id: str):
    """Get a specific component by ID"""
    api_logger.info(f"📦 Fetching component: {component_id}")
    
    component_path = f"app/storage/components/{component_id}.json"
    
    if not os.path.exists(component_path):
        api_logger.error(f"❌ Component not found: {component_id}")
        raise HTTPException(status_code=404, detail="Component not found")
    
    try:
        with open(component_path, 'r') as f:
            component_data = json.load(f)
        
        api_logger.info(f"✅ Component loaded: {component_data.get('name')}")
        return component_data
    except Exception as e:
        api_logger.error(f"❌ Error reading component: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))