#!/usr/bin/env python3
"""
Subtitle Generator with Audio and Word Highlighting
"""

import json
import os
import numpy as np
from moviepy.editor import VideoFileClip, VideoClip, concatenate_videoclips, TextClip, CompositeVideoClip
from PIL import Image, ImageDraw, ImageFont
from typing import Dict, List, Optional, Tuple

class SubtitleGenerator:
    """
    Generates subtitle-only videos with audio and optional word highlighting.
    """
    
    def __init__(self, 
                 video_width: int = 1280,
                 video_height: int = 720,
                 fps: int = 30):
        """
        Initialize subtitle generator.
        
        Args:
            video_width (int): Width of output video
            video_height (int): Height of output video
            fps (int): Video FPS
        """
        self.video_width = video_width
        self.video_height = video_height
        self.fps = fps
        
        # Default subtitle style
        self.default_style = {
            'font_size': 46,
            'text_color': (255, 255, 255, 255),        # White text
            'background_color': (0, 0, 0, 255),        # Black background
            'border_color': (0, 0, 0, 255),            # Black border
            'border_width': 2,
            'padding': 20,
            'fade_in_duration': 0.2,
            'fade_out_duration': 0.2,
            # Word highlighting options
            'highlight_words': False,
            'highlight_color': (255, 165, 0, 255),     # Orange
            'highlight_scale': 1.2,                    # Scale multiplier for highlighted words
        }
    
    def load_captions_from_json(self, json_path: str) -> Dict:
        """Load captions from JSON file."""
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                caption_data = json.load(f)
            
            print(f"📄 Loaded captions from: {json_path}")
            print(f"   📊 Total captions: {caption_data.get('total_captions', 0)}")
            if 'word_timestamps' in caption_data:
                print(f"   📝 Total words: {len(caption_data['word_timestamps'])}")
            
            return caption_data
            
        except Exception as e:
            raise Exception(f"Failed to load captions: {e}")
    
    def create_subtitle_with_word_highlighting(self, 
                                             captions: List[Dict],
                                             word_timestamps: List[Dict],
                                             total_duration: float,
                                             style: Dict = None) -> VideoFileClip:
        """
        Create subtitle video with word highlighting using TextClip.
        Shows full sentences with individual word highlighting.
        
        Args:
            captions (List[Dict]): Caption segments
            word_timestamps (List[Dict]): Individual word timestamps
            total_duration (float): Total duration
            style (Dict): Subtitle styling
            
        Returns:
            VideoFileClip: Subtitle video with highlighting
        """
        # Merge style
        subtitle_style = {**self.default_style}
        if style:
            subtitle_style.update(style)
        
        # Create background clip (black screen)
        def make_background(t):
            return np.zeros((self.video_height, self.video_width, 3), dtype=np.uint8)
        
        background_clip = VideoClip(make_background, duration=total_duration).set_fps(self.fps)
        
        all_clips = [background_clip]
        
        if subtitle_style['highlight_words'] and word_timestamps:
            print("🎨 Creating sentence-based subtitles with word highlighting...")
            
            # Create sentence clips with dynamic highlighting
            for i, caption in enumerate(captions):
                text = caption['text']
                start = caption['start']
                end = caption['end']
                duration = end - start
                
                print(f"   Creating sentence {i+1}: [{start:.1f}s-{end:.1f}s] \"{text}\"")
                
                # Find words that belong to this caption
                caption_words = []
                for word_data in word_timestamps:
                    if start <= word_data['start'] <= end:
                        caption_words.append(word_data)
                
                # Create dynamic highlighting clip for this caption
                def make_highlighted_frame(caption_text, caption_words, caption_start, caption_end, style):
                    def frame_func(t):
                        # Create frame with sentence and highlight current word
                        frame = np.zeros((self.video_height, self.video_width, 3), dtype=np.uint8)
                        
                        # Convert to PIL for text rendering
                        img = Image.fromarray(frame)
                        draw = ImageDraw.Draw(img)
                        
                        # Load font
                        try:
                            font = ImageFont.truetype('Arial', style['font_size'])
                            font_large = ImageFont.truetype('Arial', int(style['font_size'] * style['highlight_scale']))
                        except:
                            font = ImageFont.load_default()
                            font_large = font
                        
                        # Find current word being spoken with exact position matching
                        current_time = caption_start + t
                        current_word_index = None
                        current_word = None
                        
                        for idx, word_data in enumerate(caption_words):
                            if word_data['start'] <= current_time <= word_data['end']:
                                current_word = word_data['word'].strip()
                                current_word_index = idx
                                break
                        
                        # Split sentence into words
                        words = caption_text.split()
                        
                        # Calculate word positions
                        full_text = caption_text
                        bbox = draw.textbbox((0, 0), full_text, font=font)
                        full_width = bbox[2] - bbox[0]
                        full_height = bbox[3] - bbox[1]
                        
                        # Position at 30% from bottom instead of center
                        start_x = (self.video_width - full_width) // 2
                        start_y = int(self.video_height * 0.7) - full_height // 2  # 30% from bottom
                        
                        # Draw background
                        padding = style['padding']
                        draw.rectangle([start_x - padding, start_y - padding,
                                      start_x + full_width + padding, start_y + full_height + padding],
                                     fill=(0, 0, 0, 200))  # Semi-transparent background
                        
                        # Map caption words to actual spoken words using position tracking
                        spoken_word_index = 0
                        current_x = start_x
                        for caption_word_idx, word in enumerate(words):
                            # Check if this word position matches the currently spoken word
                            is_highlighted = False
                            
                            if current_word_index is not None and spoken_word_index < len(caption_words):
                                # Get the actual word from timestamps
                                spoken_word = caption_words[spoken_word_index]['word'].strip()
                                word_clean = word.replace(".", "").replace(",", "").replace("-", "").strip()
                                spoken_clean = spoken_word.replace(".", "").replace(",", "").replace("-", "").strip()
                                
                                # Check if this is the exact word being spoken right now
                                if (spoken_word_index == current_word_index and 
                                    word_clean.lower() == spoken_clean.lower()):
                                    is_highlighted = True
                                    
                                # Move to next spoken word if this one matches
                                if word_clean.lower() == spoken_clean.lower():
                                    spoken_word_index += 1
                            
                            # Choose font and color
                            use_font = font_large if is_highlighted else font
                            color = (255, 165, 0) if is_highlighted else (255, 255, 255)  # Orange or white
                            
                            # Draw word
                            draw.text((current_x, start_y), word, font=use_font, fill=color)
                            
                            # Calculate next position
                            word_bbox = draw.textbbox((current_x, start_y), word + " ", font=use_font)
                            current_x = word_bbox[2]
                        
                        return np.array(img)
                    
                    return frame_func
                
                # Create the dynamic clip
                frame_generator = make_highlighted_frame(text, caption_words, start, end, subtitle_style)
                dynamic_clip = VideoClip(frame_generator, duration=duration).set_fps(self.fps).set_start(start)
                
                all_clips.append(dynamic_clip)
        
        else:
            print("📝 Creating caption-based subtitles...")
            # Create caption-based subtitle clips (original behavior)
            for i, caption in enumerate(captions):
                text = caption['text']
                start = caption['start']
                end = caption['end']
                duration = end - start
                
                print(f"   Creating subtitle {i+1}: [{start:.1f}s-{end:.1f}s] \"{text}\"")
                
                # Create TextClip with styling
                txt_clip = TextClip(
                    text,
                    fontsize=subtitle_style['font_size'],
                    color='white',
                    font='Arial-Bold',
                    stroke_color='black',
                    stroke_width=subtitle_style['border_width'],
                    method='caption',
                    size=(self.video_width - 100, None)  # Leave margins
                ).set_duration(duration).set_start(start)
                
                # Position at 30% from bottom
                txt_clip = txt_clip.set_position(('center', int(self.video_height * 0.7)))
                
                # Add fade effects
                if subtitle_style['fade_in_duration'] > 0:
                    txt_clip = txt_clip.fadein(subtitle_style['fade_in_duration'])
                if subtitle_style['fade_out_duration'] > 0:
                    txt_clip = txt_clip.fadeout(subtitle_style['fade_out_duration'])
                
                all_clips.append(txt_clip)
        
        # Composite all clips
        final_clip = CompositeVideoClip(all_clips)
        return final_clip
    
    def generate_subtitle_video(self, 
                               captions_json: str,
                               source_video_path: str,
                               output_path: str,
                               style: Dict = None,
                               overlay_on_video: bool = True) -> str:
        """
        Generate subtitle video with audio from captions JSON.
        
        Args:
            captions_json (str): Path to captions JSON
            source_video_path (str): Path to source video for audio
            output_path (str): Path for output video
            style (Dict): Subtitle styling
            overlay_on_video (bool): If True, overlay subtitles on original video
            
        Returns:
            str: Path to output video
        """
        print(f"🎬 Generating subtitle video...")
        if overlay_on_video:
            print(f"   📺 Mode: Overlay subtitles on original video")
        else:
            print(f"   🖤 Mode: Subtitles only on black background")
        
        # Load captions
        caption_data = self.load_captions_from_json(captions_json)
        captions = caption_data['captions']
        word_timestamps = caption_data.get('word_timestamps', [])
        
        # Load source video
        source_video = None
        if source_video_path and os.path.exists(source_video_path):
            source_video = VideoFileClip(source_video_path)
            print(f"📹 Source video: {source_video.duration:.1f}s, {source_video.size}")
        else:
            print(f"❌ Source video not found: {source_video_path}")
            return None
        
        # Get duration from source video
        total_duration = source_video.duration
        
        # Use source video dimensions if overlaying
        if overlay_on_video:
            self.video_width = source_video.w
            self.video_height = source_video.h
            print(f"📹 Using source video size: {self.video_width}x{self.video_height}")
        else:
            print(f"📹 Output size: {self.video_width}x{self.video_height}")
        
        print(f"⏱️  Duration: {total_duration:.1f}s")
        
        # Merge style settings
        final_style = {**self.default_style}
        if style:
            final_style.update(style)
        
        if overlay_on_video:
            # Create subtitle overlay clips
            subtitle_clips = self.create_subtitle_overlay_clips(
                captions, word_timestamps, total_duration, final_style
            )
            
            # Composite subtitles on original video
            all_clips = [source_video] + subtitle_clips
            final_video = CompositeVideoClip(all_clips)
            
        else:
            # Create subtitle-only video (black background)
            final_video = self.create_subtitle_with_word_highlighting(
                captions, word_timestamps, total_duration, final_style
            )
            
            # Add audio from source video
            if source_video.audio is not None:
                print(f"🎵 Adding audio from source video...")
                audio_duration = min(source_video.audio.duration, total_duration)
                audio_clip = source_video.audio.subclip(0, audio_duration)
                final_video = final_video.set_audio(audio_clip)
                print(f"   ✅ Audio attached successfully (duration: {audio_duration:.1f}s)")
        
        # Save video
        print(f"💾 Saving to: {output_path}")
        try:
            final_video.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            print(f"✅ Subtitle video created: {output_path}")
            
            # Clean up
            final_video.close()
            if source_video:
                source_video.close()
            
            return output_path
            
        except Exception as e:
            print(f"❌ Error saving video: {e}")
            # Clean up on error
            if 'final_video' in locals():
                final_video.close()
            if source_video:
                source_video.close()
            raise
    
    def create_subtitle_overlay_clips(self, 
                                    captions: List[Dict],
                                    word_timestamps: List[Dict],
                                    total_duration: float,
                                    style: Dict) -> List:
        """
        Create subtitle clips that can be overlaid on video.
        
        Args:
            captions (List[Dict]): Caption segments
            word_timestamps (List[Dict]): Individual word timestamps
            total_duration (float): Total duration
            style (Dict): Subtitle styling
            
        Returns:
            List: List of subtitle clips
        """
        subtitle_clips = []
        
        if style['highlight_words'] and word_timestamps:
            print("🎨 Creating sentence-based subtitle overlays with word highlighting...")
            
            # Create subtitle overlay clips for each caption
            for i, caption in enumerate(captions):
                text = caption['text']
                start = caption['start']
                end = caption['end']
                duration = end - start
                
                print(f"   Creating subtitle overlay {i+1}: [{start:.1f}s-{end:.1f}s] \"{text}\"")
                
                # Find words that belong to this caption
                caption_words = []
                for word_data in word_timestamps:
                    if start <= word_data['start'] <= end:
                        caption_words.append(word_data)
                
                # Create subtitle clip using TextClip with highlighting
                if style['highlight_words']:
                    # Use simple TextClip approach for better alignment
                    subtitle_clip = TextClip(
                        text,
                        fontsize=style['font_size'],
                        color='white',
                        font='Arial-Bold',
                        stroke_color='black',
                        stroke_width=style['border_width']
                    ).set_duration(duration).set_start(start)
                    
                    # Add individual word highlights
                    for word_data in caption_words:
                        if start <= word_data['start'] <= end:
                            word_text = str(word_data['word']).strip()
                            
                            # Skip empty words
                            if not word_text:
                                continue
                            
                            # Create highlighted word clip with safe parameters
                            try:
                                # Convert RGBA tuple to hex color for MoviePy
                                if isinstance(style['highlight_color'], (tuple, list)):
                                    r, g, b = style['highlight_color'][:3]
                                    highlight_color = f"#{r:02x}{g:02x}{b:02x}"
                                else:
                                    highlight_color = str(style['highlight_color'])
                                
                                highlight_clip = TextClip(
                                    word_text,
                                    fontsize=int(style['font_size'] * style['highlight_scale']),
                                    color=highlight_color,
                                    font='Arial-Bold',
                                    stroke_color='black',
                                    stroke_width=int(style['border_width'])
                                ).set_duration(float(word_data['end'] - word_data['start'])).set_start(float(word_data['start']))
                            except Exception as e:
                                print(f"Warning: Could not create highlight for word '{word_text}': {e}")
                                continue
                            
                            # Position highlight clip at 30% from bottom, centered
                            y_position = int(self.video_height * 0.7)
                            highlight_clip = highlight_clip.set_position(('center', y_position))
                            
                            # Add fade effects to highlight
                            if style['fade_in_duration'] > 0:
                                highlight_clip = highlight_clip.fadein(style['fade_in_duration'])
                            if style['fade_out_duration'] > 0:
                                highlight_clip = highlight_clip.fadeout(style['fade_out_duration'])
                            
                            subtitle_clips.append(highlight_clip)
                else:
                    # Simple text overlay
                    subtitle_clip = TextClip(
                        text,
                        fontsize=style['font_size'],
                        color='white',
                        font='Arial-Bold',
                        stroke_color='black',
                        stroke_width=style['border_width']
                    ).set_duration(duration).set_start(start)
                
                # Position at 30% from bottom
                y_position = int(self.video_height * 0.7)
                subtitle_clip = subtitle_clip.set_position(('center', y_position))
                
                # Add fade effects
                if style['fade_in_duration'] > 0:
                    subtitle_clip = subtitle_clip.fadein(style['fade_in_duration'])
                if style['fade_out_duration'] > 0:
                    subtitle_clip = subtitle_clip.fadeout(style['fade_out_duration'])
                
                subtitle_clips.append(subtitle_clip)
        
        else:
            print("📝 Creating simple subtitle overlays...")
            for i, caption in enumerate(captions):
                text = caption['text']
                start = caption['start']
                end = caption['end']
                duration = end - start
                
                print(f"   Creating subtitle overlay {i+1}: [{start:.1f}s-{end:.1f}s] \"{text}\"")
                
                # Create simple text overlay
                subtitle_clip = TextClip(
                    text,
                    fontsize=style['font_size'],
                    color='white',
                    font='Arial-Bold',
                    stroke_color='black',
                    stroke_width=style['border_width'],
                    method='caption',
                    size=(self.video_width - 100, None)
                ).set_duration(duration).set_start(start)
                
                # Position at 30% from bottom
                y_position = int(self.video_height * 0.7)
                subtitle_clip = subtitle_clip.set_position(('center', y_position))
                
                # Add fade effects
                if style['fade_in_duration'] > 0:
                    subtitle_clip = subtitle_clip.fadein(style['fade_in_duration'])
                if style['fade_out_duration'] > 0:
                    subtitle_clip = subtitle_clip.fadeout(style['fade_out_duration'])
                
                subtitle_clips.append(subtitle_clip)
        
        return subtitle_clips
    
    def create_dynamic_subtitle_overlay(self, text: str, caption_words: List[Dict], 
                                      start: float, end: float, style: Dict) -> VideoClip:
        """
        Create a dynamic subtitle overlay with word highlighting.
        Shows complete sentence with only the current word highlighted.
        """
        duration = end - start
        
        # Create a frame-based dynamic subtitle that highlights words properly
        def make_subtitle_frame(t):
            # Calculate text dimensions first
            words = text.split()
            temp_img = Image.new('RGB', (self.video_width, 200), (0, 0, 0))  # Temporary image for measurements
            temp_draw = ImageDraw.Draw(temp_img)
            
            try:
                font_normal = ImageFont.truetype('Arial', style['font_size'])
                font_highlight = ImageFont.truetype('Arial', int(style['font_size'] * style['highlight_scale']))
            except:
                font_normal = ImageFont.load_default()
                font_highlight = ImageFont.load_default()
            
            temp_bbox = temp_draw.textbbox((0, 0), text, font=font_normal)
            total_width = temp_bbox[2] - temp_bbox[0]
            total_height = temp_bbox[3] - temp_bbox[1]
            
            # Create minimal frame - just enough for text with padding
            padding = 20
            text_height = total_height + 2 * padding
            text_width = min(total_width + 2 * padding, self.video_width)
            
            # Create RGBA frame for proper transparency handling
            frame = np.zeros((text_height, text_width, 4), dtype=np.uint8)  # RGBA
            
            # Convert to PIL for text rendering
            img = Image.fromarray(frame, 'RGBA')
            draw = ImageDraw.Draw(img)
            
            # Load fonts
            try:
                font_normal = ImageFont.truetype('Arial', style['font_size'])
                font_highlight = ImageFont.truetype('Arial', int(style['font_size'] * style['highlight_scale']))
            except:
                font_normal = ImageFont.load_default()
                font_highlight = font_normal
            
            # Find current word being spoken
            current_time = start + t
            current_word_data = None
            for word_data in caption_words:
                if word_data['start'] <= current_time <= word_data['end']:
                    current_word_data = word_data
                    break
            
            # Split sentence into words
            words = text.split()
            
            # Calculate total text dimensions for centering
            temp_bbox = draw.textbbox((0, 0), text, font=font_normal)
            total_width = temp_bbox[2] - temp_bbox[0]
            total_height = temp_bbox[3] - temp_bbox[1]
            
            # Position text within the smaller frame (center horizontally, top of frame vertically)
            start_x = (text_width - total_width) // 2
            start_y = padding
            
            # Pre-calculate word positions for better alignment
            word_positions = []
            temp_x = start_x
            
            for word in words:
                word_bbox = temp_draw.textbbox((0, 0), word, font=font_normal)
                word_width = word_bbox[2] - word_bbox[0]
                word_positions.append((temp_x, word_width))
                
                # Add space for next word
                space_bbox = temp_draw.textbbox((0, 0), word + " ", font=font_normal)
                temp_x += space_bbox[2] - space_bbox[0]
            
            # Map caption words to spoken words using position tracking
            spoken_word_index = 0
            
            for word_idx, word in enumerate(words):
                current_x, word_width = word_positions[word_idx]
                # Determine if this word should be highlighted
                is_highlighted = False
                use_font = font_normal
                color = (255, 255, 255)  # White (RGB)
                
                if current_word_data and spoken_word_index < len(caption_words):
                    spoken_word = caption_words[spoken_word_index]['word'].strip()
                    word_clean = word.replace(".", "").replace(",", "").replace("-", "").strip()
                    spoken_clean = spoken_word.replace(".", "").replace(",", "").replace("-", "").strip()
                    
                    # Check if this is the exact word being spoken right now
                    if (caption_words[spoken_word_index] == current_word_data and 
                        word_clean.lower() == spoken_clean.lower()):
                        is_highlighted = True
                        use_font = font_highlight
                        color = (255, 165, 0)  # Orange (RGB)
                    
                    # Move to next spoken word if this one matches
                    if word_clean.lower() == spoken_clean.lower():
                        spoken_word_index += 1
                
                # Draw border/stroke
                border_width = style['border_width']
                if border_width > 0:
                    for dx in range(-border_width, border_width + 1):
                        for dy in range(-border_width, border_width + 1):
                            if dx != 0 or dy != 0:
                                draw.text((current_x + dx, start_y + dy), word, font=use_font, fill=(0, 0, 0))
                
                # Draw main text
                draw.text((current_x, start_y), word, font=use_font, fill=color)
            
            # Convert RGBA to RGB with transparent background for MoviePy compatibility
            # Create transparent background by using the original video frame
            img_array = np.array(img)
            
            # Create RGB frame where alpha=0 areas become transparent (black with 0 alpha)
            rgb_frame = np.zeros((img.size[1], img.size[0], 3), dtype=np.uint8)
            
            # Only keep pixels where alpha > 0 (text areas)
            alpha_channel = img_array[:, :, 3]
            text_mask = alpha_channel > 0
            
            # Apply the RGB values only where there's text
            rgb_frame[text_mask] = img_array[text_mask, :3]
            
            return rgb_frame
        
        # Create the dynamic video clip and position it
        subtitle_clip = VideoClip(make_subtitle_frame, duration=duration).set_fps(self.fps)
        
        # Position at 30% from bottom, centered horizontally
        y_position = int(self.video_height * 0.7)
        return subtitle_clip.set_position(('center', y_position))


def main():
    """Generate subtitle video with audio and optional word highlighting"""
    
    print("🎬 Subtitle Generator with Audio & Word Highlighting")
    print("=" * 60)
    
    # Configuration
    captions_json = "captions.json"
    source_video = "/Users/rajeshkammaluri/mine/content_creation2/input_vids/sometalk.mp4"
    
    # Check if files exist
    if not os.path.exists(captions_json):
        print(f"❌ Error: Captions file not found: {captions_json}")
        return
    
    if not os.path.exists(source_video):
        print(f"❌ Error: Source video not found: {source_video}")
        return
    
    # Create output directory
    os.makedirs("outputs", exist_ok=True)
    
    # Initialize generator
    generator = SubtitleGenerator(
        video_width=1280,
        video_height=720,
        fps=30
    )
    
    # Test 1: Regular subtitles
    print("\n📋 TEST 1: Regular Subtitles")
    print("-" * 30)
    
    regular_style = {
        'font_size': 46,
        'text_color': (255, 255, 255, 255),        # White text
        'background_color': (0, 0, 0, 255),        # Black background
        'border_color': (0, 0, 0, 255),            # Black border
        'border_width': 2,
        'padding': 20,
        'fade_in_duration': 0.2,
        'fade_out_duration': 0.2,
        'highlight_words': False
    }
    
    try:
        regular_output = generator.generate_subtitle_video(
            captions_json=captions_json,
            source_video_path=source_video,
            output_path="outputs/subtitles_regular_black.mp4",
            style=regular_style,
            overlay_on_video=False  # Black background
        )
        print(f"✅ Regular subtitles (black): {regular_output}")
    except Exception as e:
        print(f"❌ Regular subtitles failed: {e}")
    
    # Test 2: Word highlighting on black
    print("\n📋 TEST 2: Word Highlighting (Black Background)")
    print("-" * 50)
    
    highlight_style = {
        'font_size': 46,
        'text_color': (255, 255, 255, 255),        # White text
        'background_color': (0, 0, 0, 255),        # Black background
        'border_color': (0, 0, 0, 255),            # Black border
        'border_width': 2,
        'padding': 20,
        'fade_in_duration': 0.1,
        'fade_out_duration': 0.1,
        'highlight_words': True,
        'highlight_color': (255, 165, 0, 255),     # Orange
        'highlight_scale': 1.3,                    # 30% bigger
    }
    
    try:
        highlight_output = generator.generate_subtitle_video(
            captions_json=captions_json,
            source_video_path=source_video,
            output_path="outputs/subtitles_highlighted_black.mp4",
            style=highlight_style,
            overlay_on_video=False  # Black background
        )
        print(f"✅ Word highlighting (black): {highlight_output}")
    except Exception as e:
        print(f"❌ Word highlighting failed: {e}")
    
    # Test 3: Regular subtitles on video
    print("\n📋 TEST 3: Regular Subtitles (On Video)")
    print("-" * 40)
    
    try:
        regular_overlay_output = generator.generate_subtitle_video(
            captions_json=captions_json,
            source_video_path=source_video,
            output_path="outputs/subtitles_regular_overlay.mp4",
            style=regular_style,
            overlay_on_video=True  # On original video
        )
        print(f"✅ Regular subtitles (overlay): {regular_overlay_output}")
    except Exception as e:
        print(f"❌ Regular overlay failed: {e}")
    
    # Test 4: Word highlighting on video
    print("\n📋 TEST 4: Word Highlighting (On Video)")
    print("-" * 40)
    
    try:
        highlight_overlay_output = generator.generate_subtitle_video(
            captions_json=captions_json,
            source_video_path=source_video,
            output_path="outputs/subtitles_highlighted_overlay.mp4",
            style=highlight_style,
            overlay_on_video=True  # On original video
        )
        print(f"✅ Word highlighting (overlay): {highlight_overlay_output}")
    except Exception as e:
        print(f"❌ Highlight overlay failed: {e}")
    
    print(f"\n🎉 TESTS COMPLETE!")
    print("=" * 60)
    print(f"📁 Generated files in outputs/ directory:")
    print(f"   🖤 subtitles_regular_black.mp4 - Regular captions on black background")
    print(f"   🎨 subtitles_highlighted_black.mp4 - Word highlighting on black background")
    print(f"   📺 subtitles_regular_overlay.mp4 - Regular captions on original video")
    print(f"   🎬 subtitles_highlighted_overlay.mp4 - Word highlighting on original video")
    print(f"\n🎯 All videos include original audio synchronized with subtitles")
    print(f"🎨 Highlighted versions show each word in orange as it's spoken")
    print(f"📺 Overlay versions show subtitles on top of the original video")


if __name__ == "__main__":
    main()