from moviepy import VideoFileClip, concatenate_videoclips
from typing import List, Dict, Any
import os
from app.core.logger import video_logger, service_logger
from app.models.component import Component, FootageItem
import time

class VideoProcessor:
    def __init__(self):
        self._cache = {}
        video_logger.info("🎬 Video Processor initialized")
    
    def get_clip(self, path: str) -> VideoFileClip:
        """Get video clip with caching and logging"""
        video_logger.debug(f"📂 Requesting clip: {path}")
        
        # Convert relative path to absolute path from app/storage/
        if not path.startswith('/'):
            full_path = os.path.join('app/storage/', path)
        else:
            full_path = path
        
        if not os.path.exists(full_path):
            video_logger.error(f"❌ File not found: {full_path}")
            raise FileNotFoundError(f"Video file not found: {full_path}")
        
        video_logger.debug(f"📂 Resolved path: {path} -> {full_path}")
        path = full_path  # Use the resolved path for caching and processing
        
        if path not in self._cache:
            video_logger.info(f"📥 Loading new clip: {path}")
            start_time = time.time()
            
            clip = VideoFileClip(path)
            load_time = time.time() - start_time
            
            video_logger.info(f"✅ Loaded clip: {path}")
            video_logger.info(f"   Duration: {clip.duration:.2f}s")
            video_logger.info(f"   Resolution: {clip.size}")
            video_logger.info(f"   FPS: {clip.fps}")
            video_logger.info(f"   Load time: {load_time:.2f}s")
            
            self._cache[path] = clip
        else:
            video_logger.debug(f"♻️ Using cached clip: {path}")
        
        return self._cache[path]
    
    def process_component(self, component: Component, output_path: str) -> str:
        """Process component and create final video"""
        service_logger.info("="*50)
        service_logger.info(f"🎬 STARTING COMPONENT PROCESSING")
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
        
        # Load and process clips
        service_logger.info(f"🎥 Loading {len(clips_to_process)} video clips...")
        video_clips = []
        
        for clip_info in clips_to_process:
            try:
                clip = self.get_clip(clip_info['path'])
                video_clips.append(clip)
                service_logger.info(f"  ✅ Loaded: {clip_info['name']} ({clip_info['type']})")
            except Exception as e:
                service_logger.error(f"  ❌ Failed to load {clip_info['name']}: {str(e)}")
                continue
        
        if not video_clips:
            service_logger.error("❌ No valid video clips to process")
            raise ValueError("No valid video clips found")
        
        # Apply operations
        service_logger.info("🔧 Applying operations...")
        for operation in component.operations:
            service_logger.info(f"  Operation: {operation['type']}")
            if operation['type'] == 'concatenate':
                service_logger.info(f"    Concatenating {len(video_clips)} clips")
                # Apply concatenation with transitions if specified
                
        # Concatenate all clips
        service_logger.info("🔄 Concatenating final video...")
        start_time = time.time()
        
        final_video = concatenate_videoclips(video_clips, method="compose")
        
        concat_time = time.time() - start_time
        service_logger.info(f"✅ Concatenation complete in {concat_time:.2f}s")
        service_logger.info(f"📊 Final video stats:")
        service_logger.info(f"   Duration: {final_video.duration:.2f}s")
        service_logger.info(f"   Resolution: {final_video.size}")
        
        # Save output
        service_logger.info(f"💾 Saving to: {output_path}")
        start_time = time.time()
        
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            logger=None  # Suppress moviepy logs
        )
        
        save_time = time.time() - start_time
        service_logger.info(f"✅ Video saved in {save_time:.2f}s")
        service_logger.info("="*50)
        service_logger.info("🎉 PROCESSING COMPLETE")
        service_logger.info("="*50)
        
        return output_path

video_processor = VideoProcessor()