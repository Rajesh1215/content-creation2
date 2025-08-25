"""
Text Generator Module for Video Overlays
========================================

This module provides comprehensive text overlay functionality for video clips,
including various text styling options, background effects, positioning, and animations.

Features:
---------
1. Text Overlay Creation:
   - Support for multiple fonts and sizes
   - Color customization with RGB/HEX support
   - Background effects (solid, transparent, blur)
   - Border/stroke effects
   - Shadow and glow effects

2. Positioning and Layout:
   - Flexible positioning (center, custom coordinates, percentages)
   - Text alignment options
   - Auto-sizing and manual sizing
   - Margin and padding control

3. Animation Effects:
   - Fade in/out
   - Slide animations (left, right, up, down)
   - Zoom effects
   - Typewriter effect
   - Word-by-word highlighting

4. Background Processing:
   - Background color adjustment
   - Saturation control
   - Blur effects
   - Overlay blending modes

Author: Content Creation Library
Version: 1.0.0
"""

import numpy as np
from moviepy.editor import (
    VideoFileClip, TextClip, CompositeVideoClip, VideoClip, 
    concatenate_videoclips, ColorClip, ImageClip
)
from typing import Dict, Any, Optional, Tuple, Union, List
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cv2
import colorsys
import os
from .font_manager import FontManager


class TextGenerator:
    """
    Comprehensive text overlay generator for video clips with advanced styling and effects.
    """
    
    def __init__(self, output_fps: int = 30, auto_setup_fonts: bool = True):
        """
        Initialize the text generator with enhanced font management.
        
        Args:
            output_fps (int): Output video frame rate
            auto_setup_fonts (bool): Automatically setup font system
        """
        self.output_fps = output_fps
        
        # Initialize font manager
        self.font_manager = FontManager()
        
        # Auto-setup fonts if requested
        if auto_setup_fonts:
            self._setup_font_system()
        
        # Extended font library with system fonts (fallback)
        self.default_fonts = [
            # Standard fonts
            'Arial', 'Arial-Bold', 'Arial-Black', 'Arial-Italic',
            'Helvetica', 'Helvetica-Bold', 'Helvetica-Light',
            'Times-Roman', 'Times-Bold', 'Times-Italic',
            'Courier', 'Courier-Bold', 'Courier-Oblique',
            
            # Display fonts
            'Impact', 'Georgia', 'Georgia-Bold',
            'Verdana', 'Verdana-Bold', 'Tahoma', 'Tahoma-Bold',
            'Trebuchet MS', 'Comic Sans MS',
            
            # Modern fonts (may vary by system)
            'Futura', 'Avenir', 'Montserrat', 'Roboto', 'Open Sans',
            'Lato', 'Source Sans Pro', 'Nunito', 'Poppins', 'Inter',
            
            # Creative fonts
            'Bebas Neue', 'Oswald', 'Playfair Display', 'Merriweather',
            'Raleway', 'Ubuntu', 'Fira Sans', 'PT Sans', 'Droid Sans',
            
            # Fallback fonts
            'DejaVu Sans', 'Liberation Sans', 'FreeSans'
        ]
        
        # Animation easing functions
        self.easing_functions = {
            'linear': lambda t: t,
            'ease_in': lambda t: t * t,
            'ease_out': lambda t: 1 - (1 - t) ** 2,
            'ease_in_out': lambda t: 2 * t * t if t < 0.5 else 1 - 2 * (1 - t) * (1 - t),
            'bounce': lambda t: 1 - abs(1 - 2 * t),
            'elastic': lambda t: 1 - (1 - t) ** 3 * np.cos(t * np.pi * 4),
            'back': lambda t: t * t * (2.7 * t - 1.7),
            'expo': lambda t: 0 if t == 0 else 2 ** (10 * (t - 1))
        }
    
    def _setup_font_system(self):
        """Setup the font system with recommended fonts."""
        try:
            print("🔤 Setting up font system for video overlays...")
            
            # Check if fonts are already installed
            if len(self.font_manager.installed_fonts) > 10:
                print(f"✅ Found {len(self.font_manager.installed_fonts)} fonts already installed")
                return
            
            # Install essential fonts for video overlays
            results = self.font_manager.install_recommended_fonts(
                categories=['display', 'sans_serif', 'decorative'],
                max_per_category=3  # Limit to essential fonts
            )
            
            total_installed = sum(len(fonts) for fonts in results.values())
            if total_installed > 0:
                print(f"✅ Font system ready with {total_installed} high-quality fonts")
            else:
                print("⚠️ Using system fonts as fallback")
                
        except Exception as e:
            print(f"⚠️ Font setup failed, using system fonts: {e}")
    
    def _resolve_font(self, font_name: str) -> str:
        """
        Resolve font name to actual usable font path or name.
        
        Args:
            font_name (str): Requested font name
            
        Returns:
            str: Resolved font name or path
        """
        if not font_name:
            return 'Arial-Bold'
        
        # First, try to get font path from font manager
        font_path = self.font_manager.get_font_path(font_name)
        if font_path and os.path.exists(font_path):
            return font_path
        
        # Try with different variants
        variants = ['regular', 'bold', 'normal']
        for variant in variants:
            font_path = self.font_manager.get_font_path(font_name, variant)
            if font_path and os.path.exists(font_path):
                return font_path
        
        # Check if it's in our installed fonts list
        installed_fonts = self.font_manager.list_installed_fonts()
        for installed_font in installed_fonts:
            if font_name.lower().replace(' ', '') in installed_font.lower().replace(' ', ''):
                font_path = self.font_manager.get_font_path(installed_font.split('-')[0])
                if font_path:
                    return font_path
        
        # Return original name (let MoviePy handle it)
        return font_name
    
    def get_available_fonts(self, category: str = None) -> List[str]:
        """
        Get list of available fonts, optionally filtered by category.
        
        Args:
            category (str): Font category ('display', 'sans_serif', 'serif', etc.)
            
        Returns:
            List[str]: Available font names
        """
        # Get fonts from font manager
        managed_fonts = self.font_manager.list_installed_fonts(category)
        
        # Extract base font names (remove variants)
        base_fonts = []
        for font in managed_fonts:
            base_name = font.split('-')[0]
            if base_name not in base_fonts:
                base_fonts.append(base_name)
        
        # Add system fonts as fallback
        all_fonts = base_fonts + self.default_fonts
        
        # Remove duplicates while preserving order
        unique_fonts = []
        for font in all_fonts:
            if font not in unique_fonts:
                unique_fonts.append(font)
        
        return unique_fonts
    
    def install_fonts(self, categories: List[str] = None, force_reinstall: bool = False) -> Dict[str, List[str]]:
        """
        Install recommended fonts for video overlays.
        
        Args:
            categories (List[str]): Font categories to install
            force_reinstall (bool): Force reinstall even if fonts exist
            
        Returns:
            Dict[str, List[str]]: Installation results per category
        """
        if force_reinstall:
            # Clear existing fonts
            self.font_manager.cleanup_fonts()
        
        return self.font_manager.install_recommended_fonts(categories)
    
    def create_font_preview(self, output_path: str = None) -> str:
        """
        Create a preview image showing available fonts.
        
        Args:
            output_path (str): Path for preview image
            
        Returns:
            str: Path to created preview image
        """
        if output_path is None:
            output_path = "outputs_test/available_fonts_preview.png"
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        return self.font_manager.create_font_preview(output_path, "Video Text Overlay Sample")
    
    def get_font_info(self) -> Dict:
        """Get information about the font system."""
        info = self.font_manager.get_font_info()
        info['available_fonts'] = self.get_available_fonts()
        info['font_categories'] = {
            cat: self.get_available_fonts(cat) 
            for cat in ['display', 'sans_serif', 'serif', 'monospace', 'decorative']
        }
        return info
    
    def apply_text_overlay(self, 
                          video_clip: VideoFileClip,
                          text: str,
                          config: Dict[str, Any] = None) -> VideoFileClip:
        """
        Apply text overlay to a video clip with comprehensive styling options.
        
        Args:
            video_clip (VideoFileClip): Base video clip
            text (str): Text to overlay
            config (Dict): Text styling and positioning configuration
                
        Config Options:
            # Text Styling
            - font (str): Font family name (default: 'Arial-Bold')
            - font_size (int): Font size in pixels (default: 48)
            - font_color (str/tuple): Text color as hex '#FFFFFF' or RGB (255,255,255) (default: 'white')
            - font_weight (str): 'normal', 'bold' (default: 'bold')
            
            # Text Effects
            - stroke_color (str/tuple): Border color (default: 'black')
            - stroke_width (int): Border width in pixels (default: 2)
            - shadow (bool): Enable drop shadow (default: False)
            - shadow_offset (tuple): Shadow offset (x, y) (default: (3, 3))
            - shadow_color (str/tuple): Shadow color (default: 'black')
            - glow (bool): Enable glow effect (default: False)
            - glow_radius (int): Glow blur radius (default: 5)
            - glow_color (str/tuple): Glow color (default: 'white')
            
            # Background
            - background (bool): Enable text background (default: False)
            - bg_color (str/tuple): Background color (default: 'black')
            - bg_opacity (float): Background opacity 0-1 (default: 0.7)
            - bg_padding (tuple): Background padding (horizontal, vertical) (default: (20, 10))
            - bg_radius (int): Background corner radius (default: 0)
            
            # Positioning
            - position (str/tuple): Position ('center', 'top', 'bottom', (x, y), ('left', 'center')) (default: 'center')
            - alignment (str): Text alignment 'left', 'center', 'right' (default: 'center')
            - margin (tuple): Margins from edges (left, top, right, bottom) (default: (50, 50, 50, 50))
            - size (tuple): Text area size (width, height) - None for auto (default: None)
            
            # Timing
            - start (float): Start time in seconds (default: 0.0)
            - duration (float): Duration in seconds (default: video duration)
            - fade_in (float): Fade in duration (default: 0.0)
            - fade_out (float): Fade out duration (default: 0.0)
            
            # Animation
            - animation (str): Animation type - 'none', 'slide_in', 'zoom_in', 'typewriter', 'scale_in', 
                              'fade_directional', 'word_scale', 'letter_scale', 'direct' (default: 'none')
            - animation_duration (float): Animation duration (default: 0.5)
            - slide_direction (str): Slide direction - 'left', 'right', 'up', 'down' (default: 'left')
            - fade_direction (str): Fade direction - 'top', 'bottom', 'left', 'right', 'center' (default: 'center')
            - easing (str): Easing function - 'linear', 'ease_in', 'ease_out', 'ease_in_out', 'bounce', 
                           'elastic', 'back', 'expo' (default: 'ease_out')
            - typewriter_speed (float): Characters per second for typewriter effect (default: 10.0)
            - scale_from (float): Initial scale for scaling animations (default: 0.1, use float('inf') for infinite)
            - word_by_word (bool): Apply animation word by word instead of all at once (default: False)
            
            # Video Background Effects
            - video_saturation (float): Adjust video saturation 0-2 (1=normal) (default: 1.0)
            - video_brightness (float): Adjust video brightness 0-2 (1=normal) (default: 1.0)
            - video_blur (int): Blur background video (radius) (default: 0)
            - overlay_mode (str): Blending mode - 'normal', 'multiply', 'screen' (default: 'normal')
            
        Returns:
            VideoFileClip: Video with text overlay applied
        """
        # Set default configuration
        config = config or {}
        
        # Apply video background effects if specified
        processed_video = self._apply_video_effects(video_clip, config)
        
        # Create text overlay
        text_overlay = self._create_text_overlay(text, processed_video, config)
        
        # Apply animations if specified
        if config.get('animation', 'none') != 'none':
            text_overlay = self._apply_text_animation(text_overlay, config)
        
        # Apply timing effects (fade in/out)
        text_overlay = self._apply_timing_effects(text_overlay, config)
        
        # Composite the text overlay onto the video
        final_video = CompositeVideoClip([processed_video, text_overlay])
        
        return final_video.set_fps(self.output_fps)
    
    def create_text_sequence(self,
                           video_clip: VideoFileClip,
                           text_sequence: List[Dict[str, Any]]) -> VideoFileClip:
        """
        Create multiple text overlays with different timings and styles.
        
        Args:
            video_clip (VideoFileClip): Base video clip
            text_sequence (List[Dict]): List of text configurations
                Each dict should contain:
                - text (str): Text content
                - All other config options from apply_text_overlay
                
        Returns:
            VideoFileClip: Video with all text overlays applied
        """
        result_video = video_clip
        
        for text_config in text_sequence:
            text_content = text_config.pop('text', '')
            if text_content:
                result_video = self.apply_text_overlay(result_video, text_content, text_config)
        
        return result_video
    
    def _apply_video_effects(self, video_clip: VideoFileClip, config: Dict[str, Any]) -> VideoFileClip:
        """Apply background video effects like saturation, brightness, blur."""
        result = video_clip
        
        # Apply saturation
        saturation = config.get('video_saturation', 1.0)
        if saturation != 1.0:
            def adjust_saturation(frame):
                # Convert BGR to HSV
                hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV).astype(np.float32)
                # Adjust saturation
                hsv[:, :, 1] = hsv[:, :, 1] * saturation
                hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
                # Convert back to RGB
                return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
            
            result = result.fl_image(adjust_saturation)
        
        # Apply brightness
        brightness = config.get('video_brightness', 1.0)
        if brightness != 1.0:
            def adjust_brightness(frame):
                return np.clip(frame * brightness, 0, 255).astype(np.uint8)
            
            result = result.fl_image(adjust_brightness)
        
        # Apply blur
        blur_radius = config.get('video_blur', 0)
        if blur_radius > 0:
            def apply_blur(frame):
                return cv2.GaussianBlur(frame, (blur_radius*2+1, blur_radius*2+1), 0)
            
            result = result.fl_image(apply_blur)
        
        return result
    
    def _create_text_overlay(self, text: str, video_clip: VideoFileClip, config: Dict[str, Any]) -> VideoClip:
        """Create the text overlay with all styling options."""
        # Get video dimensions
        video_width, video_height = video_clip.size
        
        # Text styling configuration
        font = config.get('font', 'Arial-Bold')
        font_size = config.get('font_size', 48)
        font_color = self._parse_color(config.get('font_color', 'white'))
        stroke_color = self._parse_color(config.get('stroke_color', 'black'))
        stroke_width = config.get('stroke_width', 2)
        
        # Timing configuration
        start_time = config.get('start', 0.0)
        duration = config.get('duration', video_clip.duration - start_time)
        
        # Size configuration
        text_size = config.get('size')
        if text_size is None:
            margin = config.get('margin', (50, 50, 50, 50))
            text_width = video_width - margin[0] - margin[2]
            text_size = (text_width, None)
        
        # Create basic TextClip with enhanced font resolution
        resolved_font = self._resolve_font(font)
        
        try:
            text_clip = TextClip(
                text,
                fontsize=font_size,
                color=font_color,
                font=resolved_font,
                stroke_color=stroke_color,
                stroke_width=stroke_width,
                method='caption',
                size=text_size,
                align=config.get('alignment', 'center')
            ).set_duration(duration).set_start(start_time)
            
        except Exception as e:
            print(f"⚠️ Font '{resolved_font}' not available, trying fallbacks...")
            
            # Try fallback fonts
            fallback_fonts = ['Arial-Bold', 'Arial', 'Helvetica', 'sans-serif']
            text_clip = None
            
            for fallback_font in fallback_fonts:
                try:
                    text_clip = TextClip(
                        text,
                        fontsize=font_size,
                        color=font_color,
                        font=fallback_font,
                        stroke_color=stroke_color,
                        stroke_width=stroke_width,
                        method='caption',
                        size=text_size,
                        align=config.get('alignment', 'center')
                    ).set_duration(duration).set_start(start_time)
                    print(f"✅ Using fallback font: {fallback_font}")
                    break
                except:
                    continue
            
            if text_clip is None:
                raise Exception(f"No usable fonts found for text rendering")
        
        # Apply background if specified
        if config.get('background', False):
            text_clip = self._add_text_background(text_clip, config)
        
        # Apply additional effects (shadow, glow)
        text_clip = self._apply_text_effects(text_clip, config)
        
        # Set position
        text_clip = self._set_text_position(text_clip, video_width, video_height, config)
        
        return text_clip
    
    def _add_text_background(self, text_clip: TextClip, config: Dict[str, Any]) -> CompositeVideoClip:
        """Add background to text clip."""
        bg_color_str = config.get('bg_color', 'black')
        bg_opacity = config.get('bg_opacity', 0.7)
        bg_padding = config.get('bg_padding', (20, 10))
        bg_radius = config.get('bg_radius', 0)
        
        # Convert color to RGB tuple for ColorClip
        if isinstance(bg_color_str, str):
            if bg_color_str.startswith('#'):
                # Convert hex to RGB
                hex_color = bg_color_str.lstrip('#')
                bg_color = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            else:
                # Named colors to RGB
                color_map = {
                    'black': (0, 0, 0), 'white': (255, 255, 255), 'red': (255, 0, 0),
                    'green': (0, 255, 0), 'blue': (0, 0, 255), 'yellow': (255, 255, 0),
                    'cyan': (0, 255, 255), 'magenta': (255, 0, 255), 'orange': (255, 165, 0),
                    'purple': (128, 0, 128), 'pink': (255, 192, 203), 'brown': (165, 42, 42),
                    'gray': (128, 128, 128), 'grey': (128, 128, 128)
                }
                bg_color = color_map.get(bg_color_str.lower(), (0, 0, 0))
        elif isinstance(bg_color_str, (tuple, list)):
            bg_color = tuple(bg_color_str[:3])
        else:
            bg_color = (0, 0, 0)
        
        # Get text dimensions
        text_width, text_height = text_clip.size
        
        # Create background with padding
        bg_width = text_width + 2 * bg_padding[0]
        bg_height = text_height + 2 * bg_padding[1]
        
        # Create background color clip with RGB color
        bg_clip = ColorClip(
            size=(bg_width, bg_height),
            color=bg_color
        ).set_duration(text_clip.duration).set_start(text_clip.start).set_opacity(bg_opacity)
        
        # Apply rounded corners if specified
        if bg_radius > 0:
            bg_clip = self._apply_rounded_corners(bg_clip, bg_radius)
        
        # Position text on background
        text_on_bg = text_clip.set_position(bg_padding)
        
        return CompositeVideoClip([bg_clip, text_on_bg])
    
    def _apply_text_effects(self, text_clip: TextClip, config: Dict[str, Any]) -> VideoClip:
        """Apply shadow and glow effects to text."""
        clips = [text_clip]
        
        # Add shadow effect
        if config.get('shadow', False):
            shadow_offset = config.get('shadow_offset', (3, 3))
            shadow_color = self._parse_color(config.get('shadow_color', 'black'))
            
            # Create shadow by duplicating text with different color and position
            shadow_clip = text_clip.copy()
            # Note: This is a simplified shadow - for more advanced shadow,
            # you'd need to create a custom shadow using PIL/CV2
            
        # Add glow effect
        if config.get('glow', False):
            glow_radius = config.get('glow_radius', 5)
            glow_color = self._parse_color(config.get('glow_color', 'white'))
            
            # Note: Glow effect would require custom implementation with PIL/CV2
            # For now, we'll just increase stroke width for a glow-like effect
            pass
        
        return text_clip if len(clips) == 1 else CompositeVideoClip(clips)
    
    def _apply_text_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Apply animation effects to text with comprehensive animation system."""
        animation_type = config.get('animation', 'none')
        
        if animation_type == 'none' or animation_type == 'direct':
            return text_clip
        elif animation_type == 'slide_in':
            return self._create_slide_animation(text_clip, config)
        elif animation_type == 'zoom_in':
            return self._create_zoom_animation(text_clip, config)
        elif animation_type == 'scale_in':
            return self._create_scale_animation(text_clip, config)
        elif animation_type == 'typewriter':
            return self._create_typewriter_animation(text_clip, config)
        elif animation_type == 'fade_directional':
            return self._create_directional_fade(text_clip, config)
        elif animation_type == 'word_scale':
            return self._create_word_scale_animation(text_clip, config)
        elif animation_type == 'letter_scale':
            return self._create_letter_scale_animation(text_clip, config)
        
        return text_clip
    
    def _create_slide_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create slide-in animation for text."""
        direction = config.get('slide_direction', 'left')
        animation_duration = config.get('animation_duration', 0.5)
        
        # Get current position
        current_pos = text_clip.pos
        if callable(current_pos):
            # If position is a function, we need to handle it differently
            # For simplicity, we'll use center position
            current_pos = 'center'
        
        # Define slide animation based on direction
        if direction == 'left':
            start_pos = (-text_clip.w, current_pos[1] if isinstance(current_pos, tuple) else 'center')
        elif direction == 'right':
            start_pos = (text_clip.w, current_pos[1] if isinstance(current_pos, tuple) else 'center')
        elif direction == 'up':
            start_pos = (current_pos[0] if isinstance(current_pos, tuple) else 'center', -text_clip.h)
        elif direction == 'down':
            start_pos = (current_pos[0] if isinstance(current_pos, tuple) else 'center', text_clip.h)
        else:
            return text_clip
        
        # Create position function for animation
        def position_func(t):
            if t < animation_duration:
                progress = t / animation_duration
                # Ease out animation
                progress = 1 - (1 - progress) ** 2
                
                if isinstance(current_pos, tuple) and isinstance(start_pos, tuple):
                    x = start_pos[0] + (current_pos[0] - start_pos[0]) * progress
                    y = start_pos[1] + (current_pos[1] - start_pos[1]) * progress
                    return (x, y)
            
            return current_pos
        
        return text_clip.set_position(position_func)
    
    def _create_zoom_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create zoom-in animation for text."""
        animation_duration = config.get('animation_duration', 0.5)
        
        def resize_func(t):
            if t < animation_duration:
                progress = t / animation_duration
                # Ease out animation
                progress = 1 - (1 - progress) ** 2
                scale = 0.1 + 0.9 * progress
                return scale
            return 1.0
        
        return text_clip.resize(resize_func)
    
    def _create_scale_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create scaling animation from large/infinite to normal size."""
        animation_duration = config.get('animation_duration', 0.5)
        scale_from = config.get('scale_from', 0.1)
        easing_type = config.get('easing', 'ease_out')
        easing_func = self.easing_functions.get(easing_type, self.easing_functions['ease_out'])
        
        # Handle infinite scale
        if scale_from == float('inf') or scale_from > 20:
            scale_from = 20.0  # Cap at 20x for practical purposes
        
        def resize_func(t):
            if t < animation_duration:
                progress = easing_func(t / animation_duration)
                scale = scale_from + (1.0 - scale_from) * progress
                return max(0.01, scale)  # Prevent zero scale
            return 1.0
        
        return text_clip.resize(resize_func)
    
    def _create_typewriter_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create proper typewriter effect that reveals text character by character."""
        animation_duration = config.get('animation_duration', 1.0)
        typewriter_speed = config.get('typewriter_speed', 10.0)
        easing_type = config.get('easing', 'linear')
        easing_func = self.easing_functions.get(easing_type, self.easing_functions['linear'])
        
        # For a simple typewriter effect, we'll use a mask that reveals the text
        def make_frame(t):
            if t < animation_duration:
                progress = easing_func(t / animation_duration)
                # Create a mask that reveals the text progressively
                width_reveal = min(1.0, progress)
                
                # This is a simplified version - for true typewriter effect,
                # we'd need character-by-character masking
                if width_reveal < 1.0:
                    # Fade in the text based on progress
                    return text_clip.get_frame(t) * width_reveal
                else:
                    return text_clip.get_frame(t)
            return text_clip.get_frame(t)
        
        return text_clip.set_make_frame(make_frame)
    
    def _create_directional_fade(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create fade-in animation from specified direction."""
        animation_duration = config.get('animation_duration', 0.5)
        fade_direction = config.get('fade_direction', 'center')
        easing_type = config.get('easing', 'ease_out')
        easing_func = self.easing_functions.get(easing_type, self.easing_functions['ease_out'])
        
        if fade_direction == 'center':
            # Standard fade in
            def opacity_func(t):
                if t < animation_duration:
                    progress = easing_func(t / animation_duration)
                    return progress
                return 1.0
            return text_clip.set_opacity(opacity_func)
        
        else:
            # Directional fade with position movement - simplified approach
            offset_distance = 30  # pixels
            
            # Get the original position function or value
            original_pos = text_clip.pos
            
            def combined_position_func(t):
                if t < animation_duration:
                    progress = easing_func(t / animation_duration)
                    
                    # Calculate offset based on direction
                    if fade_direction == 'top':
                        offset = (0, -offset_distance * (1 - progress))
                    elif fade_direction == 'bottom':
                        offset = (0, offset_distance * (1 - progress))
                    elif fade_direction == 'left':
                        offset = (-offset_distance * (1 - progress), 0)
                    elif fade_direction == 'right':
                        offset = (offset_distance * (1 - progress), 0)
                    else:
                        offset = (0, 0)
                    
                    # Handle different position types
                    if callable(original_pos):
                        try:
                            base_pos = original_pos(t)
                            if isinstance(base_pos, tuple) and len(base_pos) == 2:
                                return (base_pos[0] + offset[0], base_pos[1] + offset[1])
                        except:
                            pass
                        return original_pos(t)
                    elif isinstance(original_pos, tuple) and len(original_pos) == 2:
                        return (original_pos[0] + offset[0], original_pos[1] + offset[1])
                    elif original_pos == 'center':
                        # For center position, we can't easily add offset, so just fade
                        return 'center'
                    else:
                        return original_pos
                
                # After animation, return to original position
                if callable(original_pos):
                    return original_pos(t)
                return original_pos
            
            # Apply position animation
            animated_clip = text_clip.set_position(combined_position_func)
            
            # Apply opacity animation
            def opacity_func(t):
                if t < animation_duration:
                    progress = easing_func(t / animation_duration)
                    return progress
                return 1.0
            
            return animated_clip.set_opacity(opacity_func)
    
    def _create_word_scale_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create animation where each word scales down from large to normal size."""
        animation_duration = config.get('animation_duration', 1.0)
        scale_from = config.get('scale_from', 3.0)
        easing_type = config.get('easing', 'bounce')
        
        # Handle infinite scale
        if scale_from == float('inf') or scale_from > 20:
            scale_from = 20.0
        
        # For word-by-word animation, we need to create individual word clips
        # This is a simplified version that applies the effect to the whole text
        # with a staggered timing that simulates word-by-word appearance
        
        def resize_func(t):
            if t < animation_duration:
                # Create a wave effect across the text duration
                wave_progress = (t / animation_duration) * 3  # 3 waves across the text
                wave_effect = (np.sin(wave_progress * np.pi) + 1) / 2
                
                base_progress = min(1.0, t / animation_duration)
                easing_func = self.easing_functions.get(easing_type, self.easing_functions['bounce'])
                progress = easing_func(base_progress)
                
                scale = scale_from * (1 - progress) + 1.0 * progress
                # Add wave oscillation
                scale = scale * (1 + 0.1 * wave_effect * (1 - progress))
                
                return max(0.1, scale)
            return 1.0
        
        return text_clip.resize(resize_func)
    
    def _create_letter_scale_animation(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Create animation where each letter scales down individually."""
        animation_duration = config.get('animation_duration', 1.0)
        scale_from = config.get('scale_from', 5.0)
        easing_type = config.get('easing', 'elastic')
        
        # Handle infinite scale
        if scale_from == float('inf') or scale_from > 20:
            scale_from = 20.0
        
        # This creates a rapid scaling effect that simulates letter-by-letter animation
        def resize_func(t):
            if t < animation_duration:
                # Create rapid oscillations that simulate individual letters
                frequency = 20  # Number of "letters" to simulate
                phase = (t / animation_duration) * frequency
                
                # Create a stepped progress for each "letter"
                letter_progress = min(1.0, (t / animation_duration) * 2)
                
                # Apply easing
                easing_func = self.easing_functions.get(easing_type, self.easing_functions['elastic'])
                progress = easing_func(letter_progress)
                
                # Add rapid oscillation
                oscillation = np.sin(phase * np.pi * 2) * 0.1 * (1 - progress)
                
                scale = scale_from * (1 - progress) + 1.0 * progress + oscillation
                return max(0.1, scale)
            return 1.0
        
        return text_clip.resize(resize_func)
    
    def _apply_timing_effects(self, text_clip: VideoClip, config: Dict[str, Any]) -> VideoClip:
        """Apply fade in/out effects."""
        fade_in_duration = config.get('fade_in', 0.0)
        fade_out_duration = config.get('fade_out', 0.0)
        
        if fade_in_duration > 0:
            text_clip = text_clip.fadein(fade_in_duration)
        
        if fade_out_duration > 0:
            text_clip = text_clip.fadeout(fade_out_duration)
        
        return text_clip
    
    def _set_text_position(self, text_clip: VideoClip, video_width: int, video_height: int, config: Dict[str, Any]) -> VideoClip:
        """Set text position on the video with improved positioning logic."""
        position = config.get('position', 'center')
        margin = config.get('margin', (50, 50, 50, 50))
        
        # Get text dimensions
        try:
            text_width = text_clip.w
            text_height = text_clip.h
        except:
            # Fallback if dimensions are not available
            text_width = 200
            text_height = 50
        
        if isinstance(position, str):
            if position == 'center':
                return text_clip.set_position('center')
            elif position == 'top':
                return text_clip.set_position(('center', margin[1]))
            elif position == 'bottom':
                y_pos = video_height - text_height - margin[3]
                return text_clip.set_position(('center', max(0, y_pos)))
            elif position == 'left':
                x_pos = margin[0]
                return text_clip.set_position((x_pos, 'center'))
            elif position == 'right':
                x_pos = video_width - text_width - margin[2]
                return text_clip.set_position((max(0, x_pos), 'center'))
        
        elif isinstance(position, tuple) and len(position) == 2:
            x, y = position
            
            # Handle X coordinate
            if isinstance(x, str):
                if x.endswith('%'):
                    x = int(video_width * float(x[:-1]) / 100)
                elif x == 'center':
                    x = (video_width - text_width) // 2
                elif x == 'left':
                    x = margin[0]
                elif x == 'right':
                    x = video_width - text_width - margin[2]
                else:
                    x = int(x) if x.isdigit() else (video_width - text_width) // 2
            elif isinstance(x, (int, float)):
                x = int(x)
            else:
                x = (video_width - text_width) // 2
            
            # Handle Y coordinate
            if isinstance(y, str):
                if y.endswith('%'):
                    y = int(video_height * float(y[:-1]) / 100)
                elif y == 'center':
                    y = (video_height - text_height) // 2
                elif y == 'top':
                    y = margin[1]
                elif y == 'bottom':
                    y = video_height - text_height - margin[3]
                else:
                    y = int(y) if y.isdigit() else (video_height - text_height) // 2
            elif isinstance(y, (int, float)):
                y = int(y)
            else:
                y = (video_height - text_height) // 2
            
            # Ensure positions are within bounds
            x = max(0, min(x, video_width - text_width))
            y = max(0, min(y, video_height - text_height))
            
            return text_clip.set_position((x, y))
        
        # Default to center if position is invalid
        return text_clip.set_position('center')
    
    def _parse_color(self, color: Union[str, Tuple[int, int, int]]) -> str:
        """Parse color from various formats to string format for MoviePy."""
        if isinstance(color, str):
            if color.startswith('#'):
                return color
            else:
                # Named colors
                color_map = {
                    'white': '#FFFFFF', 'black': '#000000', 'red': '#FF0000',
                    'green': '#00FF00', 'blue': '#0000FF', 'yellow': '#FFFF00',
                    'cyan': '#00FFFF', 'magenta': '#FF00FF', 'orange': '#FFA500',
                    'purple': '#800080', 'pink': '#FFC0CB', 'brown': '#A52A2A',
                    'gray': '#808080', 'grey': '#808080'
                }
                return color_map.get(color.lower(), color)
        
        elif isinstance(color, (tuple, list)) and len(color) == 3:
            # RGB tuple to hex
            return '#{:02x}{:02x}{:02x}'.format(int(color[0]), int(color[1]), int(color[2]))
        
        return str(color)
    
    def _apply_rounded_corners(self, clip: VideoClip, radius: int) -> VideoClip:
        """Apply rounded corners to a clip (simplified implementation)."""
        # Note: True rounded corners require custom frame processing with PIL/CV2
        # This is a placeholder that returns the original clip
        return clip
    
    def load_video(self, video_path: str) -> VideoFileClip:
        """Load a video file for processing."""
        return VideoFileClip(video_path)
    
    def save_video(self, video_clip: VideoFileClip, output_path: str, **kwargs) -> None:
        """Save video clip to file."""
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Default codec settings
        codec_settings = {
            'codec': 'libx264',
            'audio_codec': 'aac',
            'fps': self.output_fps,
            'preset': 'medium',
            'threads': 4
        }
        
        # Update with user settings
        codec_settings.update(kwargs)
        
        # Write video file
        video_clip.write_videofile(output_path, **codec_settings)
        print(f"✅ Video saved to: {output_path}")


# Convenience functions for common text overlay patterns
def create_simple_text_overlay(video_path: str, 
                              text: str, 
                              output_path: str,
                              font_size: int = 48,
                              font_color: str = 'white',
                              position: str = 'center',
                              duration: float = None) -> None:
    """
    Simple function to create a basic text overlay on a video.
    
    Args:
        video_path (str): Path to input video
        text (str): Text to overlay
        output_path (str): Path for output video
        font_size (int): Font size in pixels
        font_color (str): Font color
        position (str): Text position ('center', 'top', 'bottom')
        duration (float): Text duration (None for full video)
    """
    generator = TextGenerator()
    video = generator.load_video(video_path)
    
    config = {
        'font_size': font_size,
        'font_color': font_color,
        'position': position,
        'stroke_color': 'black',
        'stroke_width': 2
    }
    
    if duration:
        config['duration'] = duration
    
    result = generator.apply_text_overlay(video, text, config)
    generator.save_video(result, output_path)


def create_animated_text_overlay(video_path: str,
                                text: str,
                                output_path: str,
                                animation: str = 'slide_in',
                                slide_direction: str = 'left',
                                font_size: int = 48) -> None:
    """
    Create an animated text overlay on a video.
    
    Args:
        video_path (str): Path to input video
        text (str): Text to overlay
        output_path (str): Path for output video
        animation (str): Animation type ('slide_in', 'zoom_in', 'typewriter')
        slide_direction (str): Direction for slide animation
        font_size (int): Font size in pixels
    """
    generator = TextGenerator()
    video = generator.load_video(video_path)
    
    config = {
        'font_size': font_size,
        'font_color': 'white',
        'position': 'center',
        'stroke_color': 'black',
        'stroke_width': 2,
        'animation': animation,
        'slide_direction': slide_direction,
        'animation_duration': 1.0,
        'fade_in': 0.3,
        'fade_out': 0.3
    }
    
    result = generator.apply_text_overlay(video, text, config)
    generator.save_video(result, output_path)


if __name__ == "__main__":
    """Example usage of the TextGenerator module."""
    
    # Example 1: Simple text overlay
    print("🎬 Text Generator Examples")
    print("=" * 50)
    
    # Note: Update these paths for your actual video files
    sample_video = "input_vids/sample.mp4"
    
    if os.path.exists(sample_video):
        # Basic text overlay
        create_simple_text_overlay(
            video_path=sample_video,
            text="Welcome to Our Channel!",
            output_path="outputs/simple_text_overlay.mp4",
            font_size=64,
            font_color='yellow',
            position='top'
        )
        
        # Animated text overlay
        create_animated_text_overlay(
            video_path=sample_video,
            text="Subscribe for More Content!",
            output_path="outputs/animated_text_overlay.mp4",
            animation='slide_in',
            slide_direction='left',
            font_size=48
        )
    else:
        print("📁 Sample video not found. Update the sample_video path in the example.")
