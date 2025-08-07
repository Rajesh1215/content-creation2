"""
Fixed Overlay Processor Module with Concatenation Approach
=========================================================

This version fixes the black screen issues by using a concatenation approach
similar to the alternative junction overlay method.
"""

import numpy as np
from moviepy.editor import VideoFileClip, CompositeVideoClip, VideoClip, concatenate_videoclips
from typing import Dict, Any, Optional, Tuple, Union
from PIL import Image, ImageFilter
import cv2


class OverlayProcessor:
    """
    Fixed overlay processor using concatenation approach to avoid black screen issues.
    """
    
    def __init__(self):
        """Initialize the overlay processor."""
        pass
    
    def apply_overlay(self, 
                     base_clip: VideoFileClip,
                     config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply overlay to base clip with flexible timing using concatenation approach.
        """
        overlay_video = config.get('video')
        if not overlay_video:
            return base_clip
        
        overlay_mode = config.get('mode', 'blend')
        start_time = config.get('start', 0.0)
        
        # Use concatenation approach for all overlay modes
        if overlay_mode == 'blend':
            return self._apply_blend_overlay_concat(base_clip, overlay_video, start_time, config)
        elif overlay_mode == 'color_key':
            return self._apply_color_key_overlay_concat(base_clip, overlay_video, start_time, config)
        elif overlay_mode == 'alpha':
            return self._apply_alpha_overlay_concat(base_clip, overlay_video, start_time, config)
        elif overlay_mode == 'advanced_blend':
            return self._apply_advanced_blend_overlay_concat(base_clip, overlay_video, start_time, config)
        elif overlay_mode == 'fullscreen':
            return self._apply_fullscreen_overlay_concat(base_clip, overlay_video, start_time, config)
        elif overlay_mode == 'spatial':
            return self._apply_spatial_overlay_concat(base_clip, overlay_video, start_time, config)
        else:
            return self._apply_blend_overlay_concat(base_clip, overlay_video, start_time, config)
    
    def apply_overlay_at_time(self, 
                             base_clip: VideoFileClip,
                             trigger_time: float,
                             config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply overlay triggered at specific time (for transition integration).
        """
        config_with_time = config.copy()
        config_with_time['start'] = trigger_time - config.get('duration', 1.0) / 2
        return self.apply_overlay(base_clip, config_with_time)
    
    def _apply_blend_overlay_concat(self, 
                                   base_clip: VideoFileClip,
                                   overlay_video: VideoFileClip,
                                   start_time: float,
                                   config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply overlay with standard alpha blending using concatenation approach.
        """
        opacity = config.get('opacity', 0.7)
        duration = config.get('duration', overlay_video.duration)
        position = config.get('position', 'center')
        scale = config.get('scale', 1.0)
        
        # Calculate overlay timing
        overlay_start = max(0, start_time)
        overlay_end = min(base_clip.duration, overlay_start + duration)
        actual_duration = overlay_end - overlay_start
        
        if actual_duration <= 0:
            return base_clip
        
        try:
            # Ensure overlay properties match base clip
            overlay_video = overlay_video.set_fps(base_clip.fps)
            
            # Split base clip into parts
            parts = []
            
            # Part 1: Before overlay
            if overlay_start > 0:
                part1 = base_clip.subclip(0, overlay_start)
                parts.append(part1)
            
            # Part 2: Overlay section
            middle_base = base_clip.subclip(overlay_start, overlay_end)
            overlay_clip = overlay_video.subclip(0, min(actual_duration, overlay_video.duration))
            
            # Scale and prepare overlay
            if scale != 1.0:
                new_size = (int(overlay_clip.w * scale), int(overlay_clip.h * scale))
                overlay_clip = overlay_clip.resize(new_size)
            
            overlay_clip = overlay_clip.set_position(position).set_opacity(opacity)
            
            # Add fade effects
            fade_duration = min(0.3, actual_duration / 4)
            if fade_duration > 0:
                overlay_clip = overlay_clip.fadein(fade_duration).fadeout(fade_duration)
            
            # Create blended middle section
            blended_middle = CompositeVideoClip([middle_base, overlay_clip], size=base_clip.size)
            blended_middle = blended_middle.set_fps(base_clip.fps)
            parts.append(blended_middle)
            
            # Part 3: After overlay
            if overlay_end < base_clip.duration:
                part3 = base_clip.subclip(overlay_end, base_clip.duration)
                parts.append(part3)
            
            # Concatenate all parts
            result = concatenate_videoclips(parts)
            
            # Preserve audio
            if hasattr(base_clip, 'audio') and base_clip.audio:
                result = result.set_audio(base_clip.audio)
            
            return result
            
        except Exception as e:
            print(f"⚠️ Blend overlay failed: {e}, returning original")
            return base_clip
    
    def _apply_fullscreen_overlay_concat(self, 
                                        base_clip: VideoFileClip,
                                        overlay_video: VideoFileClip,
                                        start_time: float,
                                        config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply fullscreen overlay using concatenation approach.
        """
        opacity = config.get('opacity', 0.7)
        duration = config.get('duration', overlay_video.duration)
        
        # Calculate timing
        overlay_start = max(0, start_time)
        overlay_end = min(base_clip.duration, overlay_start + duration)
        actual_duration = overlay_end - overlay_start
        
        if actual_duration <= 0:
            return base_clip
        
        try:
            overlay_video = overlay_video.set_fps(base_clip.fps)
            
            parts = []
            
            # Part 1: Before overlay
            if overlay_start > 0:
                parts.append(base_clip.subclip(0, overlay_start))
            
            # Part 2: Overlay section
            middle_base = base_clip.subclip(overlay_start, overlay_end)
            overlay_clip = overlay_video.subclip(0, min(actual_duration, overlay_video.duration))
            overlay_clip = overlay_clip.resize(base_clip.size).set_opacity(opacity)
            
            # Fade effects
            fade_duration = min(0.2, actual_duration / 4)
            if fade_duration > 0:
                overlay_clip = overlay_clip.fadein(fade_duration).fadeout(fade_duration)
            
            blended_middle = CompositeVideoClip([middle_base, overlay_clip], size=base_clip.size)
            blended_middle = blended_middle.set_fps(base_clip.fps)
            parts.append(blended_middle)
            
            # Part 3: After overlay
            if overlay_end < base_clip.duration:
                parts.append(base_clip.subclip(overlay_end, base_clip.duration))
            
            result = concatenate_videoclips(parts)
            if hasattr(base_clip, 'audio') and base_clip.audio:
                result = result.set_audio(base_clip.audio)
            
            return result
            
        except Exception as e:
            print(f"⚠️ Fullscreen overlay failed: {e}, returning original")
            return base_clip
    
    def _apply_color_key_overlay_concat(self, 
                                       base_clip: VideoFileClip,
                                       overlay_video: VideoFileClip,
                                       start_time: float,  # Fixed: was junction_point
                                       config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply color key overlay using concatenation approach.
        """
        key_color = config.get('key_color', (0, 0, 0))
        tolerance = config.get('tolerance', 30)
        edge_softness = config.get('edge_softness', 2)
        opacity = config.get('opacity', 1.0)
        duration = config.get('duration', overlay_video.duration)
        position = config.get('position', 'center')
        scale = config.get('scale', 1.0)
        
        # Fixed timing calculation
        overlay_start = max(0, start_time)
        overlay_end = min(base_clip.duration, overlay_start + duration)
        actual_duration = overlay_end - overlay_start
        
        if actual_duration <= 0:
            return base_clip
        
        try:
            overlay_video = overlay_video.set_fps(base_clip.fps)
            
            # Create color key transformation
            def apply_color_key_transform(get_frame, t):
                frame = get_frame(t)
                alpha_mask = np.ones((frame.shape[0], frame.shape[1]), dtype=np.float32)
                
                # Vectorized color key removal for better performance
                diff = np.sqrt(np.sum((frame.astype(np.float32) - np.array(key_color))**2, axis=2))
                
                # Hard key
                alpha_mask[diff <= tolerance] = 0.0
                
                # Soft edge
                soft_edge_mask = (diff > tolerance) & (diff <= tolerance + edge_softness)
                alpha_mask[soft_edge_mask] = (diff[soft_edge_mask] - tolerance) / edge_softness
                
                # Apply Gaussian blur for smoother edges
                if edge_softness > 0:
                    alpha_mask = cv2.GaussianBlur(alpha_mask, (5, 5), edge_softness / 2)
                
                # Apply alpha to frame
                output_frame = frame.astype(np.float32)
                for c in range(3):
                    output_frame[:, :, c] *= alpha_mask
                
                return output_frame.astype(np.uint8)
            
            parts = []
            
            # Part 1: Before overlay
            if overlay_start > 0:
                parts.append(base_clip.subclip(0, overlay_start))
            
            # Part 2: Overlay section with color key
            middle_base = base_clip.subclip(overlay_start, overlay_end)
            overlay_clip = overlay_video.subclip(0, min(actual_duration, overlay_video.duration))
            
            # Apply color key transformation
            keyed_overlay = overlay_clip.fl(apply_color_key_transform)
            
            # Scale and position
            if scale != 1.0:
                new_size = (int(keyed_overlay.w * scale), int(keyed_overlay.h * scale))
                keyed_overlay = keyed_overlay.resize(new_size)
            
            keyed_overlay = keyed_overlay.set_position(position).set_opacity(opacity)
            
            blended_middle = CompositeVideoClip([middle_base, keyed_overlay], size=base_clip.size)
            blended_middle = blended_middle.set_fps(base_clip.fps)
            parts.append(blended_middle)
            
            # Part 3: After overlay
            if overlay_end < base_clip.duration:
                parts.append(base_clip.subclip(overlay_end, base_clip.duration))
            
            result = concatenate_videoclips(parts)
            if hasattr(base_clip, 'audio') and base_clip.audio:
                result = result.set_audio(base_clip.audio)
            
            return result
            
        except Exception as e:
            print(f"⚠️ Color key overlay failed: {e}, returning original")
            return base_clip
    
    def _apply_alpha_overlay_concat(self, 
                                   base_clip: VideoFileClip,
                                   overlay_video: VideoFileClip,
                                   start_time: float,  # Fixed: was junction_point
                                   config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply alpha overlay using concatenation approach.
        """
        opacity = config.get('opacity', 1.0)
        duration = config.get('duration', overlay_video.duration)
        position = config.get('position', 'center')
        scale = config.get('scale', 1.0)
        premultiplied = config.get('premultiplied', False)
        
        # Fixed timing calculation
        overlay_start = max(0, start_time)
        overlay_end = min(base_clip.duration, overlay_start + duration)
        actual_duration = overlay_end - overlay_start
        
        if actual_duration <= 0:
            return base_clip
        
        try:
            overlay_video = overlay_video.set_fps(base_clip.fps)
            
            def apply_alpha_transform(get_frame, t):
                frame = get_frame(t)
                
                if frame.shape[2] == 4:  # RGBA
                    alpha_channel = frame[:, :, 3].astype(np.float32) / 255.0
                    rgb_channels = frame[:, :, :3].astype(np.float32)
                    
                    if premultiplied:
                        rgb_channels = np.divide(rgb_channels, alpha_channel[:, :, np.newaxis], 
                                               out=np.zeros_like(rgb_channels), 
                                               where=alpha_channel[:, :, np.newaxis] != 0)
                    
                    for c in range(3):
                        rgb_channels[:, :, c] *= alpha_channel
                    
                    return rgb_channels.astype(np.uint8)
                else:
                    return frame
            
            parts = []
            
            # Part 1: Before overlay
            if overlay_start > 0:
                parts.append(base_clip.subclip(0, overlay_start))
            
            # Part 2: Alpha overlay section
            middle_base = base_clip.subclip(overlay_start, overlay_end)
            overlay_clip = overlay_video.subclip(0, min(actual_duration, overlay_video.duration))
            
            alpha_overlay = overlay_clip.fl(apply_alpha_transform)
            
            if scale != 1.0:
                new_size = (int(alpha_overlay.w * scale), int(alpha_overlay.h * scale))
                alpha_overlay = alpha_overlay.resize(new_size)
            
            alpha_overlay = alpha_overlay.set_position(position).set_opacity(opacity)
            
            blended_middle = CompositeVideoClip([middle_base, alpha_overlay], size=base_clip.size)
            blended_middle = blended_middle.set_fps(base_clip.fps)
            parts.append(blended_middle)
            
            # Part 3: After overlay
            if overlay_end < base_clip.duration:
                parts.append(base_clip.subclip(overlay_end, base_clip.duration))
            
            result = concatenate_videoclips(parts)
            if hasattr(base_clip, 'audio') and base_clip.audio:
                result = result.set_audio(base_clip.audio)
            
            return result
            
        except Exception as e:
            print(f"⚠️ Alpha overlay failed: {e}, returning original")
            return base_clip
    
    def _apply_advanced_blend_overlay_concat(self, 
                                            base_clip: VideoFileClip,
                                            overlay_video: VideoFileClip,
                                            start_time: float,  # Fixed: was junction_point
                                            config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply advanced blend overlay using concatenation approach.
        """
        blend_mode = config.get('blend_mode', 'normal')
        opacity = config.get('opacity', 0.7)
        duration = config.get('duration', overlay_video.duration)
        position = config.get('position', 'center')
        scale = config.get('scale', 1.0)
        
        # Fixed timing calculation
        overlay_start = max(0, start_time)
        overlay_end = min(base_clip.duration, overlay_start + duration)
        actual_duration = overlay_end - overlay_start
        
        if actual_duration <= 0:
            return base_clip
        
        try:
            overlay_video = overlay_video.set_fps(base_clip.fps)
            
            def apply_blend_transform(base_frame, overlay_frame):
                base_f = base_frame.astype(np.float32) / 255.0
                overlay_f = overlay_frame.astype(np.float32) / 255.0
                
                if blend_mode == 'multiply':
                    blended = base_f * overlay_f
                elif blend_mode == 'screen':
                    blended = 1 - (1 - base_f) * (1 - overlay_f)
                elif blend_mode == 'additive':
                    blended = np.clip(base_f + overlay_f, 0, 1)
                elif blend_mode == 'subtract':
                    blended = np.clip(base_f - overlay_f, 0, 1)
                elif blend_mode == 'overlay':
                    mask = base_f < 0.5
                    blended = np.where(mask, 
                                     2 * base_f * overlay_f,
                                     1 - 2 * (1 - base_f) * (1 - overlay_f))
                elif blend_mode == 'soft_light':
                    blended = np.where(overlay_f < 0.5,
                                     base_f * (2 * overlay_f),
                                     base_f * (2 - 2 * overlay_f))
                else:  # normal
                    blended = base_f * (1 - opacity) + overlay_f * opacity
                    return (blended * 255).astype(np.uint8)
                
                final = base_f * (1 - opacity) + blended * opacity
                return (np.clip(final, 0, 1) * 255).astype(np.uint8)
            
            parts = []
            
            # Part 1: Before overlay
            if overlay_start > 0:
                parts.append(base_clip.subclip(0, overlay_start))
            
            # Part 2: Advanced blend section
            middle_base = base_clip.subclip(overlay_start, overlay_end)
            overlay_clip = overlay_video.subclip(0, min(actual_duration, overlay_video.duration))
            overlay_clip = overlay_clip.resize(base_clip.size)
            
            def make_blended_frame(t):
                base_frame = middle_base.get_frame(t)
                if t < overlay_clip.duration:
                    overlay_frame = overlay_clip.get_frame(t)
                    return apply_blend_transform(base_frame, overlay_frame)
                else:
                    return base_frame
            
            blended_middle = VideoClip(make_blended_frame, duration=actual_duration)
            blended_middle = blended_middle.set_fps(base_clip.fps)
            parts.append(blended_middle)
            
            # Part 3: After overlay
            if overlay_end < base_clip.duration:
                parts.append(base_clip.subclip(overlay_end, base_clip.duration))
            
            result = concatenate_videoclips(parts)
            if hasattr(base_clip, 'audio') and base_clip.audio:
                result = result.set_audio(base_clip.audio)
            
            return result
            
        except Exception as e:
            print(f"⚠️ Advanced blend overlay failed: {e}, returning original")
            return base_clip
    
    def _apply_spatial_overlay_concat(self, 
                                    base_clip: VideoFileClip,
                                    overlay_video: VideoFileClip,
                                    start_time: float,
                                    config: Dict[str, Any]) -> VideoFileClip:
        """
        Apply spatial overlay with bbox positioning, rotation, scaling, and optional chroma key.
        
        Config format:
        {
            'mode': 'static' or 'dynamic',  # Default: 'static'
            'bbox': (x, y, width, height),  # Position and size in pixels
            'rotation': 90,  # Degrees (can be >360 for multiple rotations)
            'scale': 1.5,  # Uniform scale or (scale_x, scale_y)
            
            # Chroma Key (optional)
            'chroma_key': True,
            'chroma_color': (0, 0, 0),  # Default: black
            'chroma_tolerance': 30,
            'chroma_softness': 2,
            
            # Dynamic Mode Only
            'end_bbox': (x2, y2, width2, height2),
            'end_rotation': 180,
            'end_scale': 0.8,
            'easing': 'ease_in_out',
            
            # General
            'duration': 3.0,
            'opacity': 0.8,
            'fade_in': 0.2,
            'fade_out': 0.2
        }
        """
        # Extract configuration
        spatial_mode = config.get('mode', 'static')
        bbox = config.get('bbox', (0, 0, overlay_video.w, overlay_video.h))
        rotation = config.get('rotation', 0)
        scale = config.get('scale', 1.0)
        
        chroma_key = config.get('chroma_key', False)
        chroma_color = config.get('chroma_color', (0, 0, 0))
        chroma_tolerance = config.get('chroma_tolerance', 30)
        chroma_softness = config.get('chroma_softness', 2)
        
        duration = config.get('duration', overlay_video.duration)
        opacity = config.get('opacity', 1.0)
        fade_in = config.get('fade_in', 0.0)
        fade_out = config.get('fade_out', 0.0)
        easing = config.get('easing', 'ease_in_out')
        
        # Dynamic mode parameters
        end_bbox = config.get('end_bbox', bbox)
        end_rotation = config.get('end_rotation', rotation)
        end_scale = config.get('end_scale', scale)
        
        # Calculate timing
        overlay_start = max(0, start_time)
        overlay_end = min(base_clip.duration, overlay_start + duration)
        actual_duration = overlay_end - overlay_start
        
        if actual_duration <= 0:
            return base_clip
        
        try:
            overlay_video = overlay_video.set_fps(base_clip.fps)
            
            parts = []
            
            # Part 1: Before overlay
            if overlay_start > 0:
                parts.append(base_clip.subclip(0, overlay_start))
            
            # Part 2: Spatial overlay section
            middle_base = base_clip.subclip(overlay_start, overlay_end)
            overlay_clip = overlay_video.subclip(0, min(actual_duration, overlay_video.duration))
            
            # Resize overlay to bbox dimensions FIRST - using proper scaling
            bbox_x, bbox_y, bbox_width, bbox_height = bbox
            print(f"📦 BBox: x={bbox_x}, y={bbox_y}, w={bbox_width}, h={bbox_height}")
            print(f"📹 Original overlay size: {overlay_clip.w}x{overlay_clip.h}")
            print(f"📐 Original aspect ratio: {overlay_clip.w/overlay_clip.h:.3f}")
            print(f"📐 Target aspect ratio: {bbox_width/bbox_height:.3f}")
            
            if (overlay_clip.w, overlay_clip.h) != (bbox_width, bbox_height):
                # Use resize with newsize parameter to force exact dimensions (stretch if needed)
                overlay_clip = overlay_clip.resize(newsize=(bbox_height, bbox_width))
                #save resized overlay
                # overlay_clip.write_videofile("resized_overlay.mp4")
                print(f"📏 Resized (stretched) overlay to bbox size: {bbox_width}x{bbox_height}")
                print(f"✅ Final overlay size: {overlay_clip.w}x{overlay_clip.h}")
            else:
                print(f"✅ Overlay already at bbox size: {bbox_width}x{bbox_height}")
            
            # Apply chroma key if enabled - use simple working approach
            if chroma_key:
                try:
                    # Use MoviePy's mask_color function for proper transparency
                    from moviepy.video.fx.mask_color import mask_color
                    
                    # Convert RGB to the format MoviePy expects
                    color_to_mask = [c/255.0 for c in chroma_color]  # Normalize to 0-1
                    threshold = chroma_tolerance / 255.0  # Normalize threshold
                    
                    overlay_clip = mask_color(overlay_clip, color=color_to_mask, thr=threshold, s=chroma_softness)
                    print(f"✅ Chroma key applied with mask_color: {chroma_color}, tolerance={chroma_tolerance}")
                except Exception as e:
                    print(f"⚠️ Chroma key error: {e}")
                    # Continue without chroma key
                    pass
            
            # Apply transformations using MoviePy methods for better stability
            spatial_overlay = overlay_clip
            
            # Handle sizing and scaling
            if spatial_mode == 'dynamic':
                # For dynamic mode - this is complex, so we'll use frame-by-frame transformation
                def dynamic_transform(get_frame, t):
                    frame = get_frame(t)
                    progress = t / actual_duration if actual_duration > 0 else 0
                    progress = self._apply_spatial_easing(progress, easing)
                    
                    current_bbox = self._interpolate_bbox(bbox, end_bbox, progress)
                    current_rotation = self._interpolate_value(rotation, end_rotation, progress)
                    current_scale = self._interpolate_scale(scale, end_scale, progress)
                    
                    # Apply transformations
                    return self._apply_spatial_transform_safe(frame, current_bbox[2:4], current_rotation, current_scale)
                
                spatial_overlay = spatial_overlay.fl(dynamic_transform)
                
                # Dynamic position
                def get_position(t):
                    progress = t / actual_duration if actual_duration > 0 else 0
                    progress = self._apply_spatial_easing(progress, easing)
                    current_bbox = self._interpolate_bbox(bbox, end_bbox, progress)
                    return (current_bbox[0], current_bbox[1])
                
                spatial_overlay = spatial_overlay.set_position(get_position)
            else:
                # Static mode - overlay is already resized to bbox dimensions
                # Apply scaling if specified
                if scale != 1.0:
                    if isinstance(scale, (int, float)):
                        target_w = int(bbox_width * scale)
                        target_h = int(bbox_height * scale)
                    elif isinstance(scale, tuple):
                        target_w = int(bbox_width * scale[0])
                        target_h = int(bbox_height * scale[1])
                    
                    spatial_overlay = spatial_overlay.resize(newsize=(target_w, target_h))
                    print(f"🔍 Applied scaling: {scale} -> {target_w}x{target_h}")
                    print(f"✅ Scaled overlay size: {spatial_overlay.w}x{spatial_overlay.h}")
                
                # Apply rotation if needed
                if rotation != 0:
                    spatial_overlay = spatial_overlay.rotate(rotation, expand=False)
                    print(f"🔄 Applied rotation: {rotation}°")
                
                # Set position (x, y from bbox)
                spatial_overlay = spatial_overlay.set_position((bbox_x, bbox_y))
                print(f"📍 Set position: ({bbox_x}, {bbox_y})")
            
            spatial_overlay = spatial_overlay.set_opacity(opacity)
            
            # Apply fade effects
            if fade_in > 0:
                spatial_overlay = spatial_overlay.fadein(min(fade_in, actual_duration / 2))
            if fade_out > 0:
                spatial_overlay = spatial_overlay.fadeout(min(fade_out, actual_duration / 2))
            
            # Composite the spatial overlay
            blended_middle = CompositeVideoClip([middle_base, spatial_overlay], size=base_clip.size)
            blended_middle = blended_middle.set_fps(base_clip.fps)
            parts.append(blended_middle)
            
            # Part 3: After overlay
            if overlay_end < base_clip.duration:
                parts.append(base_clip.subclip(overlay_end, base_clip.duration))
            
            result = concatenate_videoclips(parts)
            if hasattr(base_clip, 'audio') and base_clip.audio:
                result = result.set_audio(base_clip.audio)
            
            return result
            
        except Exception as e:
            print(f"⚠️ Spatial overlay failed: {e}, returning original")
            return base_clip
    
    def _color_distance(self, color1: np.ndarray, color2: Tuple[int, int, int]) -> float:
        """Calculate Euclidean distance between two colors."""
        return np.sqrt(sum((int(color1[i]) - color2[i]) ** 2 for i in range(3)))
    
    def _apply_chroma_key_to_frame(self, frame: np.ndarray, key_color: Tuple[int, int, int], 
                                  tolerance: int, softness: int) -> np.ndarray:
        """Apply chroma key removal to a single frame with better transparency handling."""
        # Convert frame to ensure uint8 format
        if frame.dtype != np.uint8:
            if frame.dtype == np.float64 or frame.dtype == np.float32:
                frame = (np.clip(frame, 0.0, 1.0) * 255).astype(np.uint8)
            else:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        h, w = frame.shape[:2]
        
        # Calculate color difference using improved method
        key_color_array = np.array(key_color, dtype=np.float32)
        frame_float = frame.astype(np.float32)
        
        # Use Euclidean distance in RGB space
        diff = np.sqrt(np.sum((frame_float - key_color_array)**2, axis=2))
        
        # Create alpha mask with better precision
        alpha_mask = np.ones((h, w), dtype=np.float32)
        
        # Hard key removal - completely transparent
        alpha_mask[diff <= tolerance] = 0.0
        
        # Soft edge transition for better anti-aliasing
        if softness > 0:
            soft_edge_mask = (diff > tolerance) & (diff <= tolerance + softness)
            alpha_mask[soft_edge_mask] = (diff[soft_edge_mask] - tolerance) / softness
            
            # Apply Gaussian blur for smoother edges
            alpha_mask = cv2.GaussianBlur(alpha_mask, (3, 3), softness / 3)
        
        # Apply transparency by making pixels transparent (black where alpha is 0)
        output_frame = frame.astype(np.float32)
        
        # Apply alpha mask to RGB channels - where alpha is 0, make it black
        for c in range(3):
            output_frame[:, :, c] *= alpha_mask
        
        # Keep RGB format (3 channels) for MoviePy compatibility
        return output_frame.astype(np.uint8)
    
    def _create_chroma_mask(self, frame: np.ndarray, key_color: Tuple[int, int, int], 
                           tolerance: int, softness: int) -> np.ndarray:
        """Create a grayscale mask for chroma keying (for use with MoviePy masks)."""
        # Convert frame to ensure uint8 format
        if frame.dtype != np.uint8:
            if frame.dtype == np.float64 or frame.dtype == np.float32:
                frame = (np.clip(frame, 0.0, 1.0) * 255).astype(np.uint8)
            else:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        h, w = frame.shape[:2]
        
        # Calculate color difference using improved method
        key_color_array = np.array(key_color, dtype=np.float32)
        frame_float = frame.astype(np.float32)
        
        # Use Euclidean distance in RGB space
        diff = np.sqrt(np.sum((frame_float - key_color_array)**2, axis=2))
        
        # Create alpha mask with better precision
        alpha_mask = np.ones((h, w), dtype=np.float32)
        
        # Hard key removal - completely transparent
        alpha_mask[diff <= tolerance] = 0.0
        
        # Soft edge transition for better anti-aliasing
        if softness > 0:
            soft_edge_mask = (diff > tolerance) & (diff <= tolerance + softness)
            alpha_mask[soft_edge_mask] = (diff[soft_edge_mask] - tolerance) / softness
            
            # Apply Gaussian blur for smoother edges
            alpha_mask = cv2.GaussianBlur(alpha_mask, (3, 3), softness / 3)
        
        # Return grayscale mask (values 0-255)
        return (alpha_mask * 255).astype(np.uint8)
    
    def _simple_chroma_key(self, frame: np.ndarray, key_color: Tuple[int, int, int], tolerance: int) -> np.ndarray:
        """Simple chroma key that makes matching pixels black/transparent."""
        # Ensure uint8 format
        if frame.dtype != np.uint8:
            if frame.dtype == np.float64 or frame.dtype == np.float32:
                frame = (np.clip(frame, 0.0, 1.0) * 255).astype(np.uint8)
            else:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        # Calculate color difference
        key_color_array = np.array(key_color, dtype=np.float32)
        frame_float = frame.astype(np.float32)
        diff = np.sqrt(np.sum((frame_float - key_color_array)**2, axis=2))
        
        # Create mask where pixels are close to key color
        mask = diff <= tolerance
        
        # Make matching pixels black (effectively transparent in composition)
        output_frame = frame.copy()
        output_frame[mask] = [0, 0, 0]  # Set to black
        
        return output_frame
    
    def _apply_chroma_key_direct(self, frame: np.ndarray, key_color: Tuple[int, int, int], 
                                tolerance: int, softness: int) -> np.ndarray:
        """Apply chroma key by creating transparency using mask-based approach."""
        # This method will be used differently - we'll create a proper mask clip separately
        # For now, let's use a more aggressive approach to remove black pixels
        
        # Ensure uint8 format
        if frame.dtype != np.uint8:
            if frame.dtype == np.float64 or frame.dtype == np.float32:
                frame = (np.clip(frame, 0.0, 1.0) * 255).astype(np.uint8)
            else:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        # Calculate color difference using improved method
        key_color_array = np.array(key_color, dtype=np.float32)
        frame_float = frame.astype(np.float32)
        
        # Use Euclidean distance in RGB space
        diff = np.sqrt(np.sum((frame_float - key_color_array)**2, axis=2))
        
        # Create alpha mask
        alpha_mask = np.ones((frame.shape[0], frame.shape[1]), dtype=np.float32)
        
        # Hard key removal - completely transparent
        alpha_mask[diff <= tolerance] = 0.0
        
        # Soft edge transition
        if softness > 0:
            soft_edge_mask = (diff > tolerance) & (diff <= tolerance + softness)
            alpha_mask[soft_edge_mask] = (diff[soft_edge_mask] - tolerance) / softness
            
            # Apply Gaussian blur for smoother edges
            alpha_mask = cv2.GaussianBlur(alpha_mask, (3, 3), softness / 3)
        
        # Apply alpha to make pixels transparent
        # Instead of creating RGBA, we'll make transparent pixels very dark (almost black)
        # This will help with compositing
        output_frame = frame.astype(np.float32)
        for c in range(3):
            output_frame[:, :, c] *= alpha_mask
        
        return output_frame.astype(np.uint8)
    
    def _apply_rotation_scale_to_frame(self, frame: np.ndarray, target_size: Tuple[int, int],
                                     rotation: float, scale: Union[float, Tuple[float, float]]) -> np.ndarray:
        """Apply rotation and scaling transformations to frame without positioning."""
        # Convert frame to ensure uint8 format
        if frame.dtype != np.uint8:
            if frame.dtype == np.float64 or frame.dtype == np.float32:
                frame = (np.clip(frame, 0.0, 1.0) * 255).astype(np.uint8)
            else:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        h, w = frame.shape[:2]
        target_w, target_h = target_size
        
        # Handle scale
        if isinstance(scale, (int, float)):
            scale_x = scale_y = scale
        else:
            scale_x, scale_y = scale
        
        # First resize to target size if needed
        if (w, h) != (target_w, target_h):
            frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
        
        # Apply rotation if needed
        if rotation != 0:
            # Calculate rotation matrix around center
            center = (target_w // 2, target_h // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, rotation, 1.0)
            
            # Apply rotation with transparent background
            frame = cv2.warpAffine(frame, rotation_matrix, (target_w, target_h), 
                                 flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_TRANSPARENT)
        
        # Apply final scaling if different from 1.0
        if scale_x != 1.0 or scale_y != 1.0:
            final_w = int(target_w * scale_x)
            final_h = int(target_h * scale_y)
            frame = cv2.resize(frame, (final_w, final_h), interpolation=cv2.INTER_LANCZOS4)
        
        return frame
    
    def _apply_spatial_transform_safe(self, frame: np.ndarray, target_size: Tuple[int, int],
                                    rotation: float, scale: Union[float, Tuple[float, float]]) -> np.ndarray:
        """Safer spatial transformation method that avoids corruption."""
        # Convert frame to ensure uint8 format
        if frame.dtype != np.uint8:
            if frame.dtype == np.float64 or frame.dtype == np.float32:
                frame = (np.clip(frame, 0.0, 1.0) * 255).astype(np.uint8)
            else:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        h, w = frame.shape[:2]
        target_w, target_h = target_size
        
        # Handle scale
        if isinstance(scale, (int, float)):
            scale_x = scale_y = scale
        else:
            scale_x, scale_y = scale
        
        # Apply transformations step by step with error checking
        try:
            # First resize to target size if needed
            if (w, h) != (target_w, target_h):
                frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
            
            # Apply rotation if needed (only if reasonable)
            if rotation != 0 and abs(rotation) < 3600:  # Limit to 10 full rotations max
                # Calculate rotation matrix around center
                center = (target_w // 2, target_h // 2)
                rotation_matrix = cv2.getRotationMatrix2D(center, rotation, 1.0)
                
                # Apply rotation with transparent background
                frame = cv2.warpAffine(frame, rotation_matrix, (target_w, target_h), 
                                     flags=cv2.INTER_LANCZOS4, 
                                     borderMode=cv2.BORDER_CONSTANT,
                                     borderValue=(0, 0, 0, 0) if frame.shape[2] == 4 else (0, 0, 0))
            
            # Apply final scaling if different from 1.0
            if scale_x != 1.0 or scale_y != 1.0:
                final_w = max(1, int(target_w * scale_x))
                final_h = max(1, int(target_h * scale_y))
                frame = cv2.resize(frame, (final_w, final_h), interpolation=cv2.INTER_LANCZOS4)
        
        except Exception as e:
            print(f"⚠️ Spatial transform error: {e}, returning original frame")
            # Return original frame if transformation fails
            if frame.dtype != np.uint8:
                frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        return frame
    
    def _interpolate_bbox(self, start_bbox: Tuple[int, int, int, int], 
                         end_bbox: Tuple[int, int, int, int], progress: float) -> Tuple[int, int, int, int]:
        """Interpolate between two bounding boxes."""
        x1, y1, w1, h1 = start_bbox
        x2, y2, w2, h2 = end_bbox
        
        x = int(x1 + (x2 - x1) * progress)
        y = int(y1 + (y2 - y1) * progress)
        w = int(w1 + (w2 - w1) * progress)
        h = int(h1 + (h2 - h1) * progress)
        
        return (x, y, w, h)
    
    def _interpolate_value(self, start_value: float, end_value: float, progress: float) -> float:
        """Interpolate between two values."""
        return start_value + (end_value - start_value) * progress
    
    def _interpolate_scale(self, start_scale: Union[float, Tuple[float, float]], 
                          end_scale: Union[float, Tuple[float, float]], progress: float) -> Union[float, Tuple[float, float]]:
        """Interpolate between two scale values."""
        if isinstance(start_scale, (int, float)) and isinstance(end_scale, (int, float)):
            return self._interpolate_value(start_scale, end_scale, progress)
        
        # Handle tuple scales
        if isinstance(start_scale, (int, float)):
            start_scale = (start_scale, start_scale)
        if isinstance(end_scale, (int, float)):
            end_scale = (end_scale, end_scale)
        
        x_scale = self._interpolate_value(start_scale[0], end_scale[0], progress)
        y_scale = self._interpolate_value(start_scale[1], end_scale[1], progress)
        
        return (x_scale, y_scale)
    
    def _apply_spatial_easing(self, progress: float, easing: str) -> float:
        """Apply easing function to progress value."""
        progress = max(0.0, min(1.0, progress))  # Clamp to 0-1
        
        if easing == 'linear':
            return progress
        elif easing == 'ease_in':
            return progress * progress * progress
        elif easing == 'ease_out':
            return 1 - (1 - progress) ** 3
        elif easing == 'ease_in_out':
            return progress * progress * (3.0 - 2.0 * progress)
        elif easing == 'bounce':
            if progress < 0.5:
                return 2 * progress * progress
            else:
                return 1 - 2 * (1 - progress) * (1 - progress)
        else:
            return progress  # Default to linear
    
    def get_overlay_presets(self) -> Dict[str, Dict[str, Any]]:
        """Get predefined overlay presets for common use cases."""
        return {
            'subtle_overlay': {
                'mode': 'blend',
                'opacity': 0.3,
                'position': 'center',
                'scale': 1.0
            },
            'green_screen': {
                'mode': 'color_key',
                'key_color': (0, 255, 0),
                'tolerance': 50,
                'edge_softness': 3,
                'opacity': 1.0
            },
            'black_removal': {
                'mode': 'color_key',
                'key_color': (0, 0, 0),
                'tolerance': 30,
                'edge_softness': 2,
                'opacity': 1.0
            },
            'light_overlay': {
                'mode': 'advanced_blend',
                'blend_mode': 'screen',
                'opacity': 0.6,
                'position': 'center'
            },
            'shadow_overlay': {
                'mode': 'advanced_blend',
                'blend_mode': 'multiply',
                'opacity': 0.5,
                'position': 'center'
            },
            'additive_glow': {
                'mode': 'advanced_blend',
                'blend_mode': 'additive',
                'opacity': 0.4,
                'position': 'center'
            },
            # Spatial overlay presets
            'spatial_static': {
                'mode': 'spatial',
                'bbox': (100, 100, 400, 300),
                'rotation': 0,
                'scale': 1.0,
                'chroma_key': False,
                'opacity': 0.8
            },
            'spatial_rotating': {
                'mode': 'spatial',
                'bbox': (200, 200, 300, 300),
                'rotation': 0,
                'end_rotation': 360,
                'scale': 1.0,
                'chroma_key': True,
                'chroma_color': (0, 0, 0),
                'opacity': 0.9,
                'easing': 'ease_in_out'
            },
            'spatial_moving_scaling': {
                'mode': 'spatial',
                'bbox': (50, 50, 200, 200),
                'end_bbox': (500, 400, 300, 300),
                'scale': 0.5,
                'end_scale': 1.5,
                'rotation': 0,
                'end_rotation': 180,
                'chroma_key': True,
                'chroma_color': (0, 0, 0),
                'opacity': 0.8,
                'fade_in': 0.3,
                'fade_out': 0.3,
                'easing': 'ease_in_out'
            },
            'chroma_black_removal': {
                'mode': 'spatial',
                'bbox': (0, 0, 800, 600),
                'chroma_key': True,
                'chroma_color': (0, 0, 0),
                'chroma_tolerance': 30,
                'chroma_softness': 3,
                'opacity': 1.0
            }
        }