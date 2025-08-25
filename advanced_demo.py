#!/usr/bin/env python3
"""
Advanced Demo: TextGenerator Features Showcase
==============================================

This script demonstrates various advanced features of the TextGenerator module.
"""

import vid_lib
import os

def main():
    """Demonstrate advanced TextGenerator features."""
    
    print("🎬 Advanced TextGenerator Demo")
    print("=" * 50)
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    # Video configuration
    input_video = "input_vids/vid1.mp4"
    
    # Create output directory
    os.makedirs("outputs_test", exist_ok=True)
    
    print(f"📹 Input video: {input_video}")
    
    # Load video
    video = text_generator.load_video(input_video)
    print(f"📏 Video info: {video.size}, duration: {video.duration:.2f}s")
    
    # Demo 1: Multiple text overlays with different styles
    print("\n🎨 Demo 1: Multiple Text Styles")
    
    text_sequence = [
        {
            'text': "Chapter 1",
            'font_size': 72,
            'font_color': '#4ECDC4',  # Teal
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'top',
            'start': 0.5,
            'duration': 2.0,
            'fade_in': 0.3,
            'fade_out': 0.3
        },
        {
            'text': "Introduction",
            'font_size': 48,
            'font_color': 'white',
            'stroke_color': '#4ECDC4',
            'stroke_width': 2,
            'background': True,
            'bg_color': (0, 0, 0),  # RGB black
            'bg_opacity': 0.8,
            'bg_padding': (20, 10),
            'position': ('center', '30%'),
            'start': 1.0,
            'duration': 2.5,
            'fade_in': 0.5,
            'fade_out': 0.5
        },
        {
            'text': "Stay Tuned for More!",
            'font_size': 44,
            'font_color': '#FFE66D',  # Yellow
            'stroke_color': 'black',
            'stroke_width': 3,
            'position': 'bottom',
            'margin': (50, 50, 50, 80),
            'start': 5.0,
            'duration': 2.0,
            'fade_in': 0.3,
            'fade_out': 0.3
        }
    ]
    
    sequence_result = text_generator.create_text_sequence(video, text_sequence)
    
    output_path_1 = "outputs_test/advanced_multiple_texts.mp4"
    print(f"💾 Saving multiple texts demo: {output_path_1}")
    text_generator.save_video(sequence_result, output_path_1)
    
    # Demo 2: Video effects with text
    print("\n🌟 Demo 2: Video Effects + Text")
    
    effects_config = {
        'font_size': 52,
        'font_color': '#FF6B6B',  # Coral red
        'stroke_color': 'white',
        'stroke_width': 2,
        'position': 'center',
        'background': True,
        'bg_color': '#000080',  # Navy blue
        'bg_opacity': 0.9,
        'bg_padding': (30, 15),
        'start': 1.5,
        'duration': 4.0,
        'fade_in': 0.5,
        'fade_out': 0.5,
        'video_saturation': 0.6,  # Desaturate background
        'video_brightness': 0.7,  # Darken background
    }
    
    effects_result = text_generator.apply_text_overlay(
        video, 
        "Enhanced Video Experience!", 
        effects_config
    )
    
    output_path_2 = "outputs_test/advanced_video_effects.mp4"
    print(f"💾 Saving video effects demo: {output_path_2}")
    text_generator.save_video(effects_result, output_path_2)
    
    # Demo 3: Different positions
    print("\n📍 Demo 3: Positioning Demo")
    
    position_configs = [
        {
            'text': "TOP TEXT",
            'font_size': 40,
            'font_color': 'cyan',
            'position': 'top',
            'start': 0.5,
            'duration': 1.5
        },
        {
            'text': "CENTER TEXT",
            'font_size': 48,
            'font_color': 'yellow',
            'position': 'center',
            'start': 2.0,
            'duration': 1.5
        },
        {
            'text': "BOTTOM TEXT",
            'font_size': 40,
            'font_color': 'magenta',
            'position': 'bottom',
            'start': 3.5,
            'duration': 1.5
        },
        {
            'text': "LEFT SIDE",
            'font_size': 36,
            'font_color': 'orange',
            'position': 'left',
            'start': 5.0,
            'duration': 1.5
        },
        {
            'text': "RIGHT SIDE",
            'font_size': 36,
            'font_color': 'green',
            'position': 'right',
            'start': 6.0,
            'duration': 1.0
        }
    ]
    
    # Add stroke to all position demos
    for config in position_configs:
        config['stroke_color'] = 'black'
        config['stroke_width'] = 2
    
    position_result = text_generator.create_text_sequence(video, position_configs)
    
    output_path_3 = "outputs_test/advanced_positions.mp4"
    print(f"💾 Saving positions demo: {output_path_3}")
    text_generator.save_video(position_result, output_path_3)
    
    print("\n✅ All advanced demos completed successfully!")
    print("📁 Generated files:")
    print(f"   • {output_path_1}")
    print(f"   • {output_path_2}")
    print(f"   • {output_path_3}")
    
    # Show file sizes
    print("\n📊 Output file information:")
    for path in [output_path_1, output_path_2, output_path_3]:
        if os.path.exists(path):
            size_mb = os.path.getsize(path) / (1024 * 1024)
            print(f"   {os.path.basename(path)}: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()