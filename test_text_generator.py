#!/usr/bin/env python3
"""
Test script for the TextGenerator module
========================================

This script demonstrates the various features of the TextGenerator module
including basic text overlays, styling options, animations, and effects.
"""

import vid_lib
import os
from pathlib import Path

def test_text_generator():
    """Test the TextGenerator with various configurations."""
    
    print("🎬 Testing TextGenerator Module")
    print("=" * 50)
    
    # Initialize the text generator
    text_generator = vid_lib.TextGenerator()
    
    # Use a sample video from the testing.py
    video_path = "input_vids/vid1.mp4"
    
    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        print("📝 Please update the video_path variable with a valid video file.")
        return
    
    # Load the video
    print(f"📹 Loading video: {video_path}")
    video = text_generator.load_video(video_path)
    video = video.resize((1080, 1920))  # Standard vertical video size
    print(f"📏 Video dimensions: {video.size}, duration: {video.duration:.2f}s")
    
    # Create outputs directory
    os.makedirs("outputs_test", exist_ok=True)
    
    # Test 1: Basic text overlay
    print("\n🔤 Test 1: Basic Text Overlay")
    basic_config = {
        'font_size': 64,
        'font_color': 'white',
        'stroke_color': 'black',
        'stroke_width': 3,
        'position': 'center',
        'duration': 3.0,
        'start': 1.0
    }
    
    basic_result = text_generator.apply_text_overlay(
        video, 
        "Welcome to Our Channel!", 
        basic_config
    )
    
    output_path_1 = "outputs_test/basic_text_overlay.mp4"
    if not os.path.exists(output_path_1):
        text_generator.save_video(basic_result, output_path_1)
        print(f"✅ Basic text overlay saved: {output_path_1}")
    else:
        print(f"⏭️ Basic text overlay already exists: {output_path_1}")
    
    # Test 2: Text with background and styling
    print("\n🎨 Test 2: Styled Text with Background")
    styled_config = {
        'font_size': 48,
        'font_color': '#FFD700',  # Gold color
        'font': 'Arial-Bold',
        'stroke_color': '#000080',  # Navy blue
        'stroke_width': 2,
        'background': True,
        'bg_color': 'black',
        'bg_opacity': 0.8,
        'bg_padding': (30, 15),
        'position': ('center', '20%'),
        'duration': 4.0,
        'start': 0.5,
        'fade_in': 0.5,
        'fade_out': 0.5
    }
    
    styled_result = text_generator.apply_text_overlay(
        video,
        "Subscribe for Amazing Content!",
        styled_config
    )
    
    output_path_2 = "outputs_test/styled_text_overlay.mp4"
    if not os.path.exists(output_path_2):
        text_generator.save_video(styled_result, output_path_2)
        print(f"✅ Styled text overlay saved: {output_path_2}")
    else:
        print(f"⏭️ Styled text overlay already exists: {output_path_2}")
    
    # Test 3: Animated text with video effects
    print("\n🌟 Test 3: Animated Text with Video Effects")
    animated_config = {
        'font_size': 56,
        'font_color': '#FF6B6B',  # Coral red
        'stroke_color': 'white',
        'stroke_width': 2,
        'position': 'bottom',
        'margin': (50, 50, 50, 100),
        'animation': 'slide_in',
        'slide_direction': 'left',
        'animation_duration': 1.0,
        'duration': 5.0,
        'start': 2.0,
        'video_saturation': 0.7,  # Desaturate background slightly
        'video_brightness': 0.8,  # Darken background slightly
        'fade_in': 0.3,
        'fade_out': 0.3
    }
    
    animated_result = text_generator.apply_text_overlay(
        video,
        "Don't Forget to Like & Share!",
        animated_config
    )
    
    output_path_3 = "outputs_test/animated_text_overlay.mp4"
    if not os.path.exists(output_path_3):
        text_generator.save_video(animated_result, output_path_3)
        print(f"✅ Animated text overlay saved: {output_path_3}")
    else:
        print(f"⏭️ Animated text overlay already exists: {output_path_3}")
    
    # Test 4: Multiple text sequence
    print("\n📝 Test 4: Multiple Text Sequence")
    text_sequence = [
        {
            'text': "Chapter 1",
            'font_size': 72,
            'font_color': '#4ECDC4',  # Teal
            'position': 'top',
            'start': 0.5,
            'duration': 2.0,
            'animation': 'zoom_in',
            'animation_duration': 0.8,
            'fade_out': 0.5
        },
        {
            'text': "The Beginning",
            'font_size': 48,
            'font_color': 'white',
            'stroke_color': '#4ECDC4',
            'stroke_width': 2,
            'position': ('center', '40%'),
            'start': 1.0,
            'duration': 2.5,
            'animation': 'slide_in',
            'slide_direction': 'right',
            'fade_in': 0.3,
            'fade_out': 0.3
        },
        {
            'text': "Stay Tuned!",
            'font_size': 40,
            'font_color': '#FFE66D',  # Yellow
            'background': True,
            'bg_color': '#FF6B6B',
            'bg_opacity': 0.9,
            'bg_padding': (25, 12),
            'position': 'bottom',
            'start': 6.0,
            'duration': 2.0,
            'animation': 'typewriter',
            'animation_duration': 1.5
        }
    ]
    
    sequence_result = text_generator.create_text_sequence(video, text_sequence)
    
    output_path_4 = "outputs_test/text_sequence_overlay.mp4"
    if not os.path.exists(output_path_4):
        text_generator.save_video(sequence_result, output_path_4)
        print(f"✅ Text sequence overlay saved: {output_path_4}")
    else:
        print(f"⏭️ Text sequence overlay already exists: {output_path_4}")
    
    # Test 5: Using convenience functions
    print("\n⚡ Test 5: Convenience Functions")
    
    # Simple overlay using convenience function
    if not os.path.exists("outputs_test/convenience_simple.mp4"):
        vid_lib.text_generator.create_simple_text_overlay(
            video_path=video_path,
            text="Created with Convenience Function!",
            output_path="outputs_test/convenience_simple.mp4",
            font_size=50,
            font_color='#FF9999',
            position='center'
        )
        print("✅ Convenience simple overlay created")
    else:
        print("⏭️ Convenience simple overlay already exists")
    
    # Animated overlay using convenience function
    if not os.path.exists("outputs_test/convenience_animated.mp4"):
        vid_lib.text_generator.create_animated_text_overlay(
            video_path=video_path,
            text="Animated Convenience Function!",
            output_path="outputs_test/convenience_animated.mp4",
            animation='slide_in',
            slide_direction='up',
            font_size=44
        )
        print("✅ Convenience animated overlay created")
    else:
        print("⏭️ Convenience animated overlay already exists")
    
    print("\n🎉 All tests completed successfully!")
    print("📁 Check the 'outputs_test' directory for generated videos.")
    
    # Display summary
    print("\n📊 Test Summary:")
    print("================")
    test_files = [
        "basic_text_overlay.mp4",
        "styled_text_overlay.mp4", 
        "animated_text_overlay.mp4",
        "text_sequence_overlay.mp4",
        "convenience_simple.mp4",
        "convenience_animated.mp4"
    ]
    
    for file in test_files:
        path = f"outputs_test/{file}"
        status = "✅ Created" if os.path.exists(path) else "❌ Missing"
        print(f"  {file}: {status}")


def test_color_parsing():
    """Test color parsing functionality."""
    print("\n🎨 Testing Color Parsing")
    print("=" * 30)
    
    text_gen = vid_lib.TextGenerator()
    
    test_colors = [
        'white', 'black', 'red', 'blue', '#FF5733', 
        (255, 128, 0), [100, 200, 50], '#00FFFF'
    ]
    
    for color in test_colors:
        parsed = text_gen._parse_color(color)
        print(f"  {color} -> {parsed}")


def demonstrate_config_options():
    """Demonstrate all configuration options."""
    print("\n📚 Configuration Options Demo")
    print("=" * 40)
    
    sample_config = {
        # Text Styling
        'font': 'Arial-Bold',
        'font_size': 48,
        'font_color': 'white',
        'font_weight': 'bold',
        
        # Text Effects
        'stroke_color': 'black',
        'stroke_width': 2,
        'shadow': False,
        'shadow_offset': (3, 3),
        'shadow_color': 'black',
        'glow': False,
        'glow_radius': 5,
        'glow_color': 'white',
        
        # Background
        'background': False,
        'bg_color': 'black',
        'bg_opacity': 0.7,
        'bg_padding': (20, 10),
        'bg_radius': 0,
        
        # Positioning
        'position': 'center',
        'alignment': 'center',
        'margin': (50, 50, 50, 50),
        'size': None,
        
        # Timing
        'start': 0.0,
        'duration': 5.0,
        'fade_in': 0.0,
        'fade_out': 0.0,
        
        # Animation
        'animation': 'none',
        'animation_duration': 0.5,
        'slide_direction': 'left',
        
        # Video Background Effects
        'video_saturation': 1.0,
        'video_brightness': 1.0,
        'video_blur': 0,
        'overlay_mode': 'normal',
    }
    
    print("Sample configuration:")
    for key, value in sample_config.items():
        print(f"  {key}: {value}")
    
    print("\nPosition options:")
    print("  String: 'center', 'top', 'bottom', 'left', 'right'")
    print("  Tuple: (x, y), ('center', 100), (50, 'bottom')")
    print("  Percentage: ('50%', '25%')")
    
    print("\nAnimation options:")
    print("  'none', 'slide_in', 'zoom_in', 'typewriter'")
    
    print("\nColor formats:")
    print("  Named: 'white', 'black', 'red', 'blue'")
    print("  Hex: '#FFFFFF', '#FF5733'")
    print("  RGB: (255, 255, 255), [100, 150, 200]")


if __name__ == "__main__":
    """Run all tests for the TextGenerator module."""
    try:
        test_color_parsing()
        demonstrate_config_options()
        test_text_generator()
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🏁 Testing completed!")