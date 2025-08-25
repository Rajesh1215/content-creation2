#!/usr/bin/env python3
"""
Quick Test: Enhanced TextGenerator Core Features
===============================================

Testing the main new features without problematic animations.
"""

import vid_lib
import os

def main():
    """Test core enhanced features."""
    
    print("🎬 Quick Enhanced TextGenerator Test")
    print("=" * 50)
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    print(f"🔤 Available fonts: {len(text_generator.default_fonts)}")
    print(f"🎨 Easing functions: {list(text_generator.easing_functions.keys())}")
    
    # Video configuration
    input_video = "input_vids/vid1.mp4"
    
    # Create output directory
    os.makedirs("outputs_test", exist_ok=True)
    
    # Load video
    video = text_generator.load_video(input_video)
    print(f"📏 Video info: {video.size}, duration: {video.duration:.2f}s")
    
    # Test 1: Fixed positioning
    print("\n📍 Test 1: Fixed Positioning")
    
    positioning_tests = [
        {
            'text': "LEFT SIDE FIXED",
            'font_size': 36,
            'font_color': '#FF6B6B',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'left',
            'start': 0.5,
            'duration': 2.0
        },
        {
            'text': "RIGHT SIDE FIXED",
            'font_size': 36,
            'font_color': '#4ECDC4',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'right',
            'start': 1.5,
            'duration': 2.0
        }
    ]
    
    positioning_result = text_generator.create_text_sequence(video, positioning_tests)
    
    output_path_1 = "outputs_test/quick_positioning.mp4"
    print(f"💾 Saving: {output_path_1}")
    text_generator.save_video(positioning_result, output_path_1)
    
    # Test 2: New animations (safe ones)
    print("\n🌟 Test 2: New Animations")
    
    animation_tests = [
        {
            'text': "TYPEWRITER TEST",
            'font': 'Courier-Bold',
            'font_size': 40,
            'font_color': '#00FF00',
            'stroke_color': 'black',
            'stroke_width': 1,
            'position': 'top',
            'start': 1.0,
            'duration': 3.0,
            'animation': 'typewriter',
            'animation_duration': 2.0
        },
        {
            'text': "SCALING FROM BIG!",
            'font': 'Impact',
            'font_size': 48,
            'font_color': '#FF00FF',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'center',
            'start': 3.0,
            'duration': 3.0,
            'animation': 'scale_in',
            'scale_from': 10.0,
            'animation_duration': 1.5,
            'easing': 'bounce'
        },
        {
            'text': "DIRECT APPEARANCE",
            'font': 'Arial-Black',
            'font_size': 44,
            'font_color': '#FFD700',
            'stroke_color': 'black',
            'stroke_width': 2,
            'position': 'bottom',
            'start': 5.0,
            'duration': 2.0,
            'animation': 'direct'
        }
    ]
    
    animation_result = text_generator.create_text_sequence(video, animation_tests)
    
    output_path_2 = "outputs_test/quick_animations.mp4"
    print(f"💾 Saving: {output_path_2}")
    text_generator.save_video(animation_result, output_path_2)
    
    # Test 3: Advanced scaling
    print("\n🎯 Test 3: Advanced Scaling")
    
    scaling_config = {
        'font': 'Verdana-Bold',
        'font_size': 50,
        'font_color': '#8A2BE2',
        'stroke_color': 'white',
        'stroke_width': 2,
        'position': 'center',
        'start': 1.0,
        'duration': 4.0,
        'animation': 'word_scale',
        'scale_from': 8.0,
        'animation_duration': 3.0,
        'easing': 'elastic'
    }
    
    scaling_result = text_generator.apply_text_overlay(
        video, 
        "WORD SCALING EFFECT", 
        scaling_config
    )
    
    output_path_3 = "outputs_test/quick_scaling.mp4"
    print(f"💾 Saving: {output_path_3}")
    text_generator.save_video(scaling_result, output_path_3)
    
    print("\n✅ Quick test completed!")
    
    # Check results
    test_files = [output_path_1, output_path_2, output_path_3]
    for path in test_files:
        filename = os.path.basename(path)
        if os.path.exists(path):
            size_mb = os.path.getsize(path) / (1024 * 1024)
            print(f"   ✅ {filename}: {size_mb:.2f} MB")
        else:
            print(f"   ❌ {filename}: Failed")


if __name__ == "__main__":
    main()