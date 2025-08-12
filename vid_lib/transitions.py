"""
Transition Processor Module
==========================

This module handles all video transition types with automatic junction point detection
and clean modular architecture.

Features:
---------
1. Core Transitions:
   - Fade transitions (cross, out_in, black, white)
   - Slide transitions (left, right, up, down)
   - Zoom transitions (zoom_in, zoom_out)
   - Mask-based transitions with color assignments
   - Concatenation transitions with junction detection

2. Junction Point Detection:
   - Automatic detection of transition points
   - Support for mask start/end points
   - Consistent junction handling across all transition types

3. Modular Integration:
   - Clean interfaces for effects and overlay integration
   - Standardized timing and positioning
   - Effect stacking capabilities

Author: Content Creation Library
Version: 2.0.0
"""

import numpy as np
from moviepy.editor import *
from typing import Tuple, List, Dict, Optional, Union, Any
import os
from pathlib import Path


class TransitionProcessor:
    """
    Core transition processor with junction point detection and modular integration.
    
    This class handles all video transitions and provides standardized junction points
    for effects and overlay processors to use.
    """
    
    def __init__(self, output_fps: int = 30):
        """
        Initialize the transition processor.
        
        Args:
            output_fps (int): Output video frame rate
        """
        self.output_fps = output_fps
        self.last_junction_point = None
        self.last_junction_duration = None
    
    def create_transition(self, 
                         video1: VideoFileClip, 
                         video2: VideoFileClip,
                         transition_type: str = 'fade',
                         transition_config: Dict[str, Any] = None) -> Tuple[VideoFileClip, Dict[str, float]]:
        """
        Create a basic transition between two videos.
        
        Args:
            video1 (VideoFileClip): First video clip
            video2 (VideoFileClip): Second video clip
            transition_type (str): Type of transition ('fade', 'slide', 'zoom_in', 'zoom_out', 'mask', 'concatenate')
            transition_config (Dict): Transition-specific configuration
            
        Returns:
            Tuple[VideoFileClip, Dict]: Video with transition applied and junction info
                Junction info contains: 'start', 'end', 'duration', 'center'
        """
        # Set default configuration
        transition_config = transition_config or {}
        
        # Create base transition and detect junction point
        base_transition = self._create_base_transition(
            video1, video2, transition_type, transition_config
        )
        
        # Calculate junction range
        junction_info = self._calculate_junction_range()
        
        return base_transition.set_fps(self.output_fps), junction_info
    
    def create_complete_transition(self, 
                                  video1: VideoFileClip, 
                                  video2: VideoFileClip,
                                  transition_type: str = 'fade',
                                  transition_config: Dict[str, Any] = None,
                                  effects_config: Dict[str, Any] = None,
                                  overlay_config: Dict[str, Any] = None,
                                  zoom_config: Dict[str, Any] = None) -> Tuple[VideoFileClip, Dict[str, float]]:
        """
        Create a complete transition with integrated effects (legacy method).
        
        For independent usage, use individual processors directly.
        
        Args:
            video1 (VideoFileClip): First video clip
            video2 (VideoFileClip): Second video clip
            transition_type (str): Type of transition ('fade', 'slide', 'zoom_in', 'zoom_out', 'mask', 'concatenate')
            transition_config (Dict): Transition-specific configuration
            effects_config (Dict): Effects configuration (brightness, saturation, etc.)
            overlay_config (Dict): Overlay configuration
            zoom_config (Dict): Zoom configuration
            
        Returns:
            Tuple[VideoFileClip, Dict]: Complete transition with all effects applied and junction info
        """
        # Set default configurations
        transition_config = transition_config or {}
        effects_config = effects_config or {}
        overlay_config = overlay_config or {}
        zoom_config = zoom_config or {}
        
        # Create base transition and detect junction point
        base_transition = self._create_base_transition(
            video1, video2, transition_type, transition_config
        )
        
        # Apply effects if specified
        if effects_config:
            from .effects import EffectsProcessor
            effects_processor = EffectsProcessor()
            base_transition = effects_processor.apply_effects_at_time(
                base_transition, 
                self.last_junction_point,
                effects_config
            )
        
        # Apply overlays if specified
        if overlay_config:
            from .overlays import OverlayProcessor
            overlay_processor = OverlayProcessor()
            base_transition = overlay_processor.apply_overlay_at_time(
                base_transition,
                self.last_junction_point,
                overlay_config
            )
        
        # Apply zoom if specified
        if zoom_config:
            from .zoom_integration import ZoomProcessor
            zoom_processor = ZoomProcessor()
            base_transition = zoom_processor.apply_zoom_at_time(
                base_transition,
                self.last_junction_point,
                zoom_config
            )
        
        # Calculate junction range
        junction_info = self._calculate_junction_range()
        
        return base_transition.set_fps(self.output_fps), junction_info
    
    def _calculate_junction_range(self) -> Dict[str, float]:
        """
        Calculate junction range information based on last detected junction point.
        
        Returns:
            Dict containing 'start', 'end', 'duration', 'center' of junction range
        """
        if self.last_junction_point is None:
            return {
                'start': 0.0,
                'end': 0.0,
                'duration': 0.0,
                'center': 0.0
            }
        
        # Calculate range based on junction duration
        half_duration = (self.last_junction_duration or 0.0) / 2
        
        return {
            'start': max(0.0, self.last_junction_point - half_duration),
            'end': self.last_junction_point + half_duration,
            'duration': self.last_junction_duration or 0.0,
            'center': self.last_junction_point
        }
    
    def _create_base_transition(self, 
                               video1: VideoFileClip, 
                               video2: VideoFileClip,
                               transition_type: str,
                               config: Dict[str, Any]) -> VideoFileClip:
        """Create base transition and set junction point."""
        
        if transition_type == 'fade':
            return self._create_fade_transition(video1, video2, config)
        elif transition_type == 'mask':
            return self._create_mask_transition(video1, video2, config)
        elif transition_type == 'concatenate':
            return self._create_concatenate_transition(video1, video2, config)
        elif transition_type == 'slide':
            return self._create_slide_transition(video1, video2, config)
        elif transition_type == 'zoom_in':
            return self._create_zoom_in_transition(video1, video2, config)
        elif transition_type == 'zoom_out':
            return self._create_zoom_out_transition(video1, video2, config)
        else:
            raise ValueError(f"Unknown transition type: {transition_type}")
    
    def _create_fade_transition(self, 
                               video1: VideoFileClip, 
                               video2: VideoFileClip,
                               config: Dict[str, Any]) -> VideoFileClip:
        """
        Create fade transition with junction point detection.
        
        Junction point for fade transitions is the midpoint of the transition.
        """
        transition_duration = config.get('duration', 0.5)
        fade_type = config.get('fade_type', 'cross')
        
        # Calculate junction point (midpoint of transition)
        self.last_junction_point = video1.duration - transition_duration / 2
        self.last_junction_duration = transition_duration
        
        # Prepare video segments
        video1_main = video1.subclip(0, video1.duration - transition_duration)
        video1_fade = video1.subclip(video1.duration - transition_duration, video1.duration)
        video2_fade = video2.subclip(0, transition_duration)
        video2_main = video2.subclip(transition_duration, video2.duration)
        
        if fade_type == "cross":
            video1_fade_out = video1_fade.fadeout(transition_duration)
            video2_fade_in = video2_fade.fadein(transition_duration)
            transition_part = CompositeVideoClip([video1_fade_out, video2_fade_in])
            final_video = concatenate_videoclips([video1_main, transition_part, video2_main])
            
        elif fade_type == "out_in":
            video1_fade_out = video1_fade.fadeout(transition_duration)
            video2_fade_in = video2_fade.fadein(transition_duration)
            final_video = concatenate_videoclips([video1_main, video1_fade_out, video2_fade_in, video2_main])
            
        elif fade_type == "black":
            half_duration = transition_duration / 2
            video1_fade_out = video1_fade.fadeout(half_duration)
            black_screen = ColorClip(size=video1.size, color=(0, 0, 0), duration=half_duration)
            video2_fade_in = video2_fade.fadein(half_duration)
            final_video = concatenate_videoclips([video1_main, video1_fade_out, black_screen, video2_fade_in, video2_main])
            
        elif fade_type == "white":
            half_duration = transition_duration / 2
            video1_fade_out = video1_fade.fadeout(half_duration)
            white_screen = ColorClip(size=video1.size, color=(255, 255, 255), duration=half_duration)
            video2_fade_in = video2_fade.fadein(half_duration)
            final_video = concatenate_videoclips([video1_main, video1_fade_out, white_screen, video2_fade_in, video2_main])
        
        return final_video
    
    def _create_mask_transition(self, 
                               video1: VideoFileClip, 
                               video2: VideoFileClip,
                               config: Dict[str, Any]) -> VideoFileClip:
        """
        Create mask-based transition with junction detection from mask timing.
        
        Junction points are detected from mask start/end or calculated from mask duration.
        """
        mask_video = config.get('mask_video')
        if not mask_video:
            raise ValueError("Mask video required for mask transition")
        
        transition_duration = config.get('duration', min(3.0, mask_video.duration))
        color_assignments = config.get('color_assignments', {
            (0, 0, 0): 1,        # Black = video1
            (255, 255, 255): 2,  # White = video2
        })
        default_video = config.get('default_video', 1)
        overlay_opacity = config.get('overlay_opacity', 0.8)
        color_tolerance = config.get('color_tolerance', 30)
        
        # Junction point detection: start of mask transition
        mask_start_time = video1.duration - transition_duration / 2
        self.last_junction_point = mask_start_time + transition_duration / 2  # Middle of mask
        self.last_junction_duration = transition_duration
        
        # Prepare video segments
        half_duration = transition_duration / 2
        video1_transition_start = max(0, video1.duration - half_duration)
        video2_transition_end = min(video2.duration, half_duration)
        
        video1_main = video1.subclip(0, video1_transition_start) if video1_transition_start > 0 else video1.subclip(0, 0.1)
        video1_transition = video1.subclip(video1_transition_start, video1.duration)
        video2_transition = video2.subclip(0, video2_transition_end)
        video2_main = video2.subclip(video2_transition_end, video2.duration) if video2_transition_end < video2.duration else video2.subclip(video2.duration - 0.1, video2.duration)
        
        # Prepare mask
        mask_transition = mask_video.subclip(0, transition_duration)
        main_w, main_h = video1.size
        
        # Resize all to same dimensions
        video1_transition = video1_transition.resize((main_w, main_h))
        video2_transition = video2_transition.resize((main_w, main_h))
        mask_transition = mask_transition.resize((main_w, main_h))
        
        def apply_mask_transition(get_frame_v1, get_frame_v2, get_frame_mask, t):
            """Apply mask-based transition logic."""
            frame_v1 = get_frame_v1(t)
            frame_v2 = get_frame_v2(t)
            frame_mask = get_frame_mask(t)
            
            # Create output frame
            if default_video == 1:
                output_frame = frame_v1.copy()
            else:
                output_frame = frame_v2.copy()
            
            overlay_pixels = []
            
            # Process each pixel based on color assignments
            for y in range(main_h):
                for x in range(main_w):
                    mask_pixel = frame_mask[y, x]
                    pixel_assigned = False
                    
                    # Check color assignments
                    for color, assignment in color_assignments.items():
                        if self._color_matches(mask_pixel, color, color_tolerance):
                            if assignment == 1:
                                output_frame[y, x] = frame_v1[y, x]
                            elif assignment == 2:
                                output_frame[y, x] = frame_v2[y, x]
                            elif assignment == 'overlay':
                                overlay_pixels.append((y, x, mask_pixel))
                            pixel_assigned = True
                            break
                    
                    # Handle unassigned pixels as overlay
                    if not pixel_assigned:
                        is_close_to_assigned = any(
                            self._color_matches(mask_pixel, color, color_tolerance * 2)
                            for color in color_assignments.keys()
                        )
                        if not is_close_to_assigned:
                            overlay_pixels.append((y, x, mask_pixel))
            
            # Apply overlay pixels
            if overlay_pixels:
                output_frame = output_frame.astype(np.float32)
                for y, x, overlay_color in overlay_pixels:
                    original = output_frame[y, x]
                    overlay = np.array(overlay_color, dtype=np.float32)
                    blended = (1 - overlay_opacity) * original + overlay_opacity * overlay
                    output_frame[y, x] = blended
            
            return output_frame.astype(np.uint8)
        
        # Create transition clips
        def create_transition_clip(v1_clip, v2_clip, mask_clip):
            def make_frame(t):
                return apply_mask_transition(
                    v1_clip.get_frame,
                    v2_clip.get_frame,
                    mask_clip.get_frame,
                    t
                )
            return VideoClip(make_frame, duration=min(half_duration, v1_clip.duration, v2_clip.duration)).set_fps(self.output_fps)
        
        # Split mask and create transition parts
        mask_part1 = mask_transition.subclip(0, half_duration)
        mask_part2 = mask_transition.subclip(half_duration, transition_duration)
        
        transition_part1 = create_transition_clip(video1_transition, video2_transition, mask_part1)
        transition_part2 = create_transition_clip(video1_transition, video2_transition, mask_part2)
        
        # Combine all parts
        final_video = concatenate_videoclips([video1_main, transition_part1, transition_part2, video2_main])
        return final_video
    
    def _create_concatenate_transition(self, 
                                     video1: VideoFileClip, 
                                     video2: VideoFileClip,
                                     config: Dict[str, Any]) -> VideoFileClip:
        """
        Create concatenation transition with clear junction point.
        
        Junction point is exactly at the end of video1/start of video2.
        """
        # Junction point is exactly where videos meet
        self.last_junction_point = video1.duration
        self.last_junction_duration = 0.0  # No transition duration for pure concatenation
        
        # Ensure same dimensions
        if video1.size != video2.size:
            video2 = video2.resize(video1.size)
        
        # Simple concatenation
        final_video = concatenate_videoclips([video1, video2])
        return final_video
    
    def _create_slide_transition(self, 
                                video1: VideoFileClip, 
                                video2: VideoFileClip,
                                config: Dict[str, Any]) -> VideoFileClip:
        """
        Create slide transition with directional movement.
        
        Supports: left, right, up, down directions.
        Junction point is the midpoint of the slide transition.
        """
        transition_duration = config.get('duration', 1.0)
        direction = config.get('direction', 'left')  # left, right, up, down
        
        # Calculate junction point (midpoint of transition)
        self.last_junction_point = video1.duration - transition_duration / 2
        self.last_junction_duration = transition_duration
        
        # Prepare video segments
        video1_main = video1.subclip(0, video1.duration - transition_duration)
        video1_slide = video1.subclip(video1.duration - transition_duration, video1.duration)
        video2_slide = video2.subclip(0, transition_duration)
        video2_main = video2.subclip(transition_duration, video2.duration)
        
        # Ensure same dimensions
        w, h = video1.size
        video2_slide = video2_slide.resize((w, h))
        
        def slide_transform(clip, t, direction, is_incoming=False):
            """Apply slide transformation based on direction."""
            progress = t / transition_duration
            
            if direction == 'left':
                if is_incoming:
                    # Video2 slides in from right
                    x_offset = w * (1 - progress)
                else:
                    # Video1 slides out to left
                    x_offset = -w * progress
            elif direction == 'right':
                if is_incoming:
                    # Video2 slides in from left
                    x_offset = -w * (1 - progress)
                else:
                    # Video1 slides out to right
                    x_offset = w * progress
            elif direction == 'up':
                if is_incoming:
                    # Video2 slides in from bottom
                    y_offset = h * (1 - progress)
                else:
                    # Video1 slides out to top
                    y_offset = -h * progress
                x_offset = 0
            elif direction == 'down':
                if is_incoming:
                    # Video2 slides in from top
                    y_offset = -h * (1 - progress)
                else:
                    # Video1 slides out to bottom
                    y_offset = h * progress
                x_offset = 0
            else:
                x_offset, y_offset = 0, 0
            
            if direction in ['left', 'right']:
                return clip.set_position((x_offset, 0))
            else:
                return clip.set_position((x_offset, y_offset))
        
        # Create sliding clips
        video1_sliding = video1_slide.set_position(lambda t: slide_transform(video1_slide, t, direction, False).pos(t))
        video2_sliding = video2_slide.set_position(lambda t: slide_transform(video2_slide, t, direction, True).pos(t))
        
        # Create composite transition
        transition_part = CompositeVideoClip([video1_sliding, video2_sliding], size=(w, h))
        transition_part = transition_part.set_duration(transition_duration)
        
        # Combine all parts
        final_video = concatenate_videoclips([video1_main, transition_part, video2_main])
        return final_video
    
    def _create_zoom_in_transition(self, 
                                  video1: VideoFileClip, 
                                  video2: VideoFileClip,
                                  config: Dict[str, Any]) -> VideoFileClip:
        """
        Create zoom-in transition where video2 zooms in from the center.
        
        Junction point is the midpoint of the zoom transition.
        """
        transition_duration = config.get('duration', 1.0)
        zoom_factor = config.get('zoom_factor', 2.0)  # How much to zoom
        
        # Calculate junction point (midpoint of transition)
        self.last_junction_point = video1.duration - transition_duration / 2
        self.last_junction_duration = transition_duration
        
        # Prepare video segments
        video1_main = video1.subclip(0, video1.duration - transition_duration)
        video1_zoom = video1.subclip(video1.duration - transition_duration, video1.duration)
        video2_zoom = video2.subclip(0, transition_duration)
        video2_main = video2.subclip(transition_duration, video2.duration)
        
        # Ensure same dimensions
        w, h = video1.size
        video2_zoom = video2_zoom.resize((w, h))
        
        def zoom_in_effect(t):
            """Create zoom-in effect for video2."""
            progress = t / transition_duration
            # Start small and grow to full size
            scale = 0.1 + (1.0 - 0.1) * progress
            opacity = progress  # Fade in as it zooms
            
            # Scale video2
            scaled_video2 = video2_zoom.resize(scale).set_opacity(opacity)
            
            # Center the scaled video
            x_pos = (w - scaled_video2.w) / 2
            y_pos = (h - scaled_video2.h) / 2
            positioned_video2 = scaled_video2.set_position((x_pos, y_pos))
            
            # Fade out video1
            faded_video1 = video1_zoom.set_opacity(1 - progress * 0.5)
            
            return CompositeVideoClip([faded_video1, positioned_video2], size=(w, h))
        
        # Create transition clip
        transition_part = zoom_in_effect(0).set_duration(transition_duration)
        transition_part = transition_part.set_make_frame(lambda t: zoom_in_effect(t).get_frame(t))
        
        # Combine all parts
        final_video = concatenate_videoclips([video1_main, transition_part, video2_main])
        return final_video
    
    def _create_zoom_out_transition(self, 
                                   video1: VideoFileClip, 
                                   video2: VideoFileClip,
                                   config: Dict[str, Any]) -> VideoFileClip:
        """
        Create zoom-out transition where video1 zooms out to reveal video2.
        
        Junction point is the midpoint of the zoom transition.
        """
        transition_duration = config.get('duration', 1.0)
        zoom_factor = config.get('zoom_factor', 2.0)  # How much to zoom out
        
        # Calculate junction point (midpoint of transition)
        self.last_junction_point = video1.duration - transition_duration / 2
        self.last_junction_duration = transition_duration
        
        # Prepare video segments
        video1_main = video1.subclip(0, video1.duration - transition_duration)
        video1_zoom = video1.subclip(video1.duration - transition_duration, video1.duration)
        video2_zoom = video2.subclip(0, transition_duration)
        video2_main = video2.subclip(transition_duration, video2.duration)
        
        # Ensure same dimensions
        w, h = video1.size
        video2_zoom = video2_zoom.resize((w, h))
        
        def zoom_out_effect(t):
            """Create zoom-out effect for video1."""
            progress = t / transition_duration
            # Start at normal size and grow larger
            scale = 1.0 + (zoom_factor - 1.0) * progress
            opacity = 1 - progress  # Fade out as it zooms
            
            # Scale video1
            scaled_video1 = video1_zoom.resize(scale).set_opacity(opacity)
            
            # Center the scaled video
            x_pos = (w - scaled_video1.w) / 2
            y_pos = (h - scaled_video1.h) / 2
            positioned_video1 = scaled_video1.set_position((x_pos, y_pos))
            
            # Fade in video2
            faded_video2 = video2_zoom.set_opacity(progress)
            
            return CompositeVideoClip([faded_video2, positioned_video1], size=(w, h))
        
        # Create transition clip
        transition_part = zoom_out_effect(0).set_duration(transition_duration)
        transition_part = transition_part.set_make_frame(lambda t: zoom_out_effect(t).get_frame(t))
        
        # Combine all parts
        final_video = concatenate_videoclips([video1_main, transition_part, video2_main])
        return final_video
    
    def _color_matches(self, pixel: np.ndarray, target_color: Tuple[int, int, int], tolerance: int) -> bool:
        """Check if pixel color matches target within tolerance."""
        return all(abs(int(pixel[i]) - target_color[i]) <= tolerance for i in range(3))
    
    def get_junction_info(self) -> Dict[str, float]:
        """
        Get information about the last transition's junction point.
        
        Returns:
            Dict containing junction_point and junction_duration
        """
        return {
            'junction_point': self.last_junction_point,
            'junction_duration': self.last_junction_duration
        }
    
    def load_video(self, video_path: str) -> VideoFileClip:
        """Load and validate video file."""
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
        return VideoFileClip(video_path)
    
    def save_video(self, clip: VideoFileClip, output_path: str,
                   codec: str = 'libx264', audio_codec: str = 'aac'):
        """Save video with optimized settings."""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        write_kwargs = {
            'fps': self.output_fps,
            'codec': codec,
            'temp_audiofile': 'temp-audio.m4a',
            'remove_temp': True,
            'verbose': False,
            'logger': None
        }
        
        if clip.audio is not None:
            write_kwargs['audio_codec'] = audio_codec
        
        clip.write_videofile(output_path, **write_kwargs)
        print(f"Video saved to: {output_path}")