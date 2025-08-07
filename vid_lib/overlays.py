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
        config_with_time['start_time'] = trigger_time - config.get('duration', 1.0) / 2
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
    
    def _color_distance(self, color1: np.ndarray, color2: Tuple[int, int, int]) -> float:
        """Calculate Euclidean distance between two colors."""
        return np.sqrt(sum((int(color1[i]) - color2[i]) ** 2 for i in range(3)))
    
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
            }
        }