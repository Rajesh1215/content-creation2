from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any
from app.models.component import Component, FootageItem
from app.core.logger import api_logger
import json
import os

# Try to import MoviePy processor, fallback to mock if not available
try:
    from app.services.video_processor import video_processor
    api_logger.info("✅ Using real MoviePy video processor")
except ImportError as e:
    api_logger.warning(f"⚠️ MoviePy not available ({e}), using mock processor")
    from app.services.video_processor_mock import mock_video_processor as video_processor

router = APIRouter()

class ProcessRequest(BaseModel):
    component_id: str
    dynamic_selections: Dict[str, str]  # slot_id -> video_path
    output_name: str

@router.post("/process")
async def process_component(request: ProcessRequest):
    """Process a component with selected dynamic footage"""
    api_logger.info("="*50)
    api_logger.info("📨 NEW PROCESS REQUEST")
    api_logger.info(f"Component ID: {request.component_id}")
    api_logger.info(f"Output: {request.output_name}")
    api_logger.info("="*50)
    
    # Log dynamic selections
    api_logger.info("📋 Dynamic footage selections:")
    for slot_id, video_path in request.dynamic_selections.items():
        api_logger.info(f"  {slot_id} -> {video_path}")
    
    try:
        # Load component JSON
        component_path = f"app/storage/components/{request.component_id}.json"
        api_logger.info(f"📂 Loading component from: {component_path}")
        
        if not os.path.exists(component_path):
            api_logger.error(f"❌ Component file not found: {component_path}")
            raise HTTPException(status_code=404, detail="Component not found")
        
        with open(component_path, 'r') as f:
            component_data = json.load(f)
        
        # Convert to Component model
        component = Component(**component_data)
        
        # Update dynamic footage with selections
        api_logger.info("🔄 Updating dynamic slots with selections...")
        for footage in component.footage.get('dynamic', []):
            if footage.id in request.dynamic_selections:
                selected_path = request.dynamic_selections[footage.id]
                footage.selected_path = selected_path
                api_logger.info(f"  ✅ Updated {footage.name}: {selected_path}")
            else:
                api_logger.warning(f"  ⚠️ No selection for slot: {footage.name}")
        
        # Process the component
        output_path = f"app/storage/output/{request.output_name}.mp4"
        api_logger.info(f"🎬 Starting video processing...")
        
        result_path = video_processor.process_component(component, output_path)
        
        api_logger.info(f"✅ Processing complete: {result_path}")
        
        return {
            "success": True,
            "output_path": result_path,
            "message": "Video processed successfully"
        }
        
    except Exception as e:
        api_logger.error(f"❌ Processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/available-videos")
async def get_available_videos():
    """Get list of available videos in input folder"""
    api_logger.info("📂 Fetching available videos...")
    
    input_dir = "app/storage/input"
    videos = []
    
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.endswith(('.mp4', '.mov', '.avi', '.mkv')):
                full_path = os.path.join(root, file)
                relative_path = os.path.relpath(full_path, 'app/storage/')
                videos.append({
                    "name": file,
                    "path": relative_path,
                    "folder": os.path.basename(root)
                })
                api_logger.debug(f"  Found: {relative_path}")
    
    api_logger.info(f"✅ Found {len(videos)} videos")
    return {"videos": videos}