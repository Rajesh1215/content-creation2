#!/usr/bin/env python3
"""
Simple Demo: TextGenerator Usage
===============================

This script demonstrates how to use the TextGenerator to add text overlays to videos.
"""

import vid_lib
import os

def main():
    """Demonstrate TextGenerator usage with a real video."""
    
    print("🎬 TextGenerator Demo")
    print("=" * 30)
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    # Video configuration
    input_video = "input_vids/vid1.mp4"
    output_video = "outputs_test/demo_text_overlay.mp4"
    
    # Create output directory
    os.makedirs("outputs_test", exist_ok=True)
    
    print(f"📹 Input video: {input_video}")
    print(f"💾 Output video: {output_video}")
    
    # Load video
    video = text_generator.load_video(input_video)
    print(f"📏 Video info: {video.size}, duration: {video.duration:.2f}s")
    
    # Configuration for text overlay
    text_config = {
        'font_size': 64,
        'font_color': '#FFD700',  # Gold
        'stroke_color': 'black',
        'stroke_width': 3,
        'position': 'center',
        'background': True,
        'bg_color': 'black',
        'bg_opacity': 0.7,
        'bg_padding': (25, 15),
        'start': 1.0,
        'duration': 4.0,
        'fade_in': 0.5,
        'fade_out': 0.5,
        'animation': 'slide_in',
        'slide_direction': 'left',
        'animation_duration': 1.0
    }
    
    # Text to overlay
    text_content = "Welcome to AI Video Creation!"
    
    print("\n⚙️ Text Configuration:")
    for key, value in text_config.items():
        print(f"  {key}: {value}")
    
    print(f"\n📝 Text content: '{text_content}'")
    
    # Apply text overlay
    print("\n🔄 Processing video with text overlay...")
    result_video = text_generator.apply_text_overlay(video, text_content, text_config)
    
    # Save the result
    print(f"💾 Saving to: {output_video}")
    text_generator.save_video(result_video, output_video)
    
    print("✅ Demo completed successfully!")
    print(f"📁 Check the output: {output_video}")


if __name__ == "__main__":
    main()