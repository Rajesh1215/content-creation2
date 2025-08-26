"""
Mock video processor for testing without MoviePy
This can be used when MoviePy is not available
"""

from typing import List, Dict, Any
import os
import time
import shutil
from app.core.logger import video_logger, service_logger
from app.models.component import Component, FootageItem

class MockVideoProcessor:
    def __init__(self):
        self._cache = {}
        video_logger.info("🎬 Mock Video Processor initialized (No actual video processing)")
    
    def get_clip(self, path: str):
        """Mock video clip loading"""
        video_logger.debug(f"📂 Mock requesting clip: {path}")
        
        # Convert relative path to absolute path from app/storage/
        if not path.startswith('/'):
            full_path = os.path.join('app/storage/', path)
        else:
            full_path = path
        
        if not os.path.exists(full_path):
            video_logger.error(f"❌ File not found: {full_path}")
            raise FileNotFoundError(f"Video file not found: {full_path}")
        
        video_logger.debug(f"📂 Resolved path: {path} -> {full_path}")
        
        if path not in self._cache:
            video_logger.info(f"📥 Mock loading clip: {path}")
            start_time = time.time()
            
            # Mock clip properties
            file_size = os.path.getsize(full_path)
            load_time = time.time() - start_time
            
            video_logger.info(f"✅ Mock loaded clip: {path}")
            video_logger.info(f"   File size: {file_size / (1024*1024):.1f} MB")
            video_logger.info(f"   Mock duration: 10.0s")
            video_logger.info(f"   Mock resolution: (1920, 1080)")
            video_logger.info(f"   Mock FPS: 30")
            video_logger.info(f"   Load time: {load_time:.2f}s")
            
            self._cache[path] = {
                'path': path,
                'duration': 10.0,
                'size': (1920, 1080),
                'fps': 30
            }
        else:
            video_logger.debug(f"♻️ Using cached mock clip: {path}")
        
        return self._cache[path]
    
    def process_component(self, component: Component, output_path: str) -> str:
        """Mock process component and create fake output"""
        service_logger.info("="*50)
        service_logger.info(f"🎬 STARTING MOCK COMPONENT PROCESSING")
        service_logger.info(f"📦 Component: {component.name}")
        service_logger.info("="*50)
        
        component.log_structure()
        
        # Collect all footage paths
        clips_to_process = []
        
        # Process static footage
        service_logger.info("📁 Processing static footage...")
        for footage in component.footage.get('static', []):
            path = footage.get_actual_path()
            if path:
                service_logger.info(f"  Adding static: {footage.name} -> {path}")
                clips_to_process.append({
                    'id': footage.id,
                    'name': footage.name,
                    'path': path,
                    'type': 'static'
                })
        
        # Process dynamic footage
        service_logger.info("📁 Processing dynamic footage...")
        for footage in component.footage.get('dynamic', []):
            path = footage.get_actual_path()
            if path:
                service_logger.info(f"  Adding dynamic: {footage.name} -> {path}")
                clips_to_process.append({
                    'id': footage.id,
                    'name': footage.name,
                    'path': path,
                    'type': 'dynamic'
                })
            else:
                service_logger.warning(f"  ⚠️ Skipping empty slot: {footage.name}")
        
        # Mock load and process clips
        service_logger.info(f"🎥 Mock loading {len(clips_to_process)} video clips...")
        video_clips = []
        total_duration = 0
        
        for clip_info in clips_to_process:
            try:
                clip = self.get_clip(clip_info['path'])
                video_clips.append(clip)
                total_duration += clip['duration']
                service_logger.info(f"  ✅ Mock loaded: {clip_info['name']} ({clip_info['type']})")
            except Exception as e:
                service_logger.error(f"  ❌ Failed to load {clip_info['name']}: {str(e)}")
                continue
        
        if not video_clips:
            service_logger.error("❌ No valid video clips to process")
            raise ValueError("No valid video clips found")
        
        # Apply operations (mock)
        service_logger.info("🔧 Applying mock operations...")
        for operation in component.operations:
            service_logger.info(f"  Mock Operation: {operation['type']}")
            if operation['type'] == 'concatenate':
                service_logger.info(f"    Mock concatenating {len(video_clips)} clips")
                
        # Mock concatenation
        service_logger.info("🔄 Mock concatenating final video...")
        start_time = time.time()
        
        # Simulate processing time
        time.sleep(1)  # Mock processing delay
        
        concat_time = time.time() - start_time
        service_logger.info(f"✅ Mock concatenation complete in {concat_time:.2f}s")
        service_logger.info(f"📊 Mock final video stats:")
        service_logger.info(f"   Duration: {total_duration:.2f}s")
        service_logger.info(f"   Resolution: (1920, 1080)")
        
        # Create mock output file
        service_logger.info(f"💾 Creating mock output: {output_path}")
        start_time = time.time()
        
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Copy one of the input files as mock output
        if clips_to_process:
            source_file = clips_to_process[0]['path']
            # Convert relative path to absolute path
            if not source_file.startswith('/'):
                source_full_path = os.path.join('app/storage/', source_file)
            else:
                source_full_path = source_file
            shutil.copy2(source_full_path, output_path)
        else:
            # Create a dummy file
            with open(output_path, 'w') as f:
                f.write("Mock video output - replace with actual video processing")
        
        save_time = time.time() - start_time
        service_logger.info(f"✅ Mock video saved in {save_time:.2f}s")
        service_logger.info("="*50)
        service_logger.info("🎉 MOCK PROCESSING COMPLETE")
        service_logger.info("="*50)
        
        return output_path

# Create instance
mock_video_processor = MockVideoProcessor()