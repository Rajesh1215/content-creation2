#!/usr/bin/env python3
"""
Simple Demo: Basic TextGenerator Usage
=====================================

This script demonstrates basic text overlay functionality without complex features.
"""

import vid_lib
import os

def main():
    """Demonstrate basic TextGenerator usage."""
    
    print("🎬 Simple TextGenerator Demo")
    print("=" * 40)
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    # Video configuration
    input_video = "input_vids/vid1.mp4"
    output_video = "outputs_test/simple_demo.mp4"
    
    # Create output directory
    os.makedirs("outputs_test", exist_ok=True)
    
    print(f"📹 Input video: {input_video}")
    print(f"💾 Output video: {output_video}")
    
    # Load video
    video = text_generator.load_video(input_video)
    print(f"📏 Video info: {video.size}, duration: {video.duration:.2f}s")
    
    # Simple configuration for text overlay (no background)
    text_config = {
        'font_size': 56,
        'font_color': 'yellow',
        'stroke_color': 'black',
        'stroke_width': 3,
        'position': 'center',
        'start': 1.0,
        'duration': 3.0,
        'fade_in': 0.5,
        'fade_out': 0.5
    }
    
    # Text to overlay
    text_content = "Hello World!"
    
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