#!/usr/bin/env python3
"""
Enhanced Demo: Advanced TextGenerator Features
==============================================

This script demonstrates all the new advanced features including:
- Extended font library
- Fixed positioning (left/right)
- New animation types (typewriter, scaling, directional fades)
- Various easing functions
"""

import vid_lib
import os

def main():
    """Demonstrate enhanced TextGenerator features."""
    
    print("🎬 Enhanced TextGenerator Demo")
    print("=" * 60)
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    # Show available fonts
    print(f"🔤 Available fonts: {len(text_generator.default_fonts)}")
    print(f"📝 Font examples: {text_generator.default_fonts[:5]}...")
    print(f"🎨 Easing functions: {list(text_generator.easing_functions.keys())}")
    
    # Video configuration
    input_video = "input_vids/vid1.mp4"
    
    # Create output directory
    os.makedirs("outputs_test", exist_ok=True)
    
    print(f"\n📹 Input video: {input_video}")
    
    # Load video
    video = text_generator.load_video(input_video)
    print(f"📏 Video info: {video.size}, duration: {video.duration:.2f}s")
    
    # Demo 1: Test positioning fixes (left/right)
    print("\n📍 Demo 1: Fixed Positioning Test")
    
    positioning_tests = [
        {
            'text': "LEFT SIDE",
            'font_size': 40,
            'font_color': '#FF6B6B',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'left',
            'start': 0.5,
            'duration': 1.5,
            'animation': 'slide_in',
            'slide_direction': 'left'
        },
        {
            'text': "RIGHT SIDE",
            'font_size': 40,
            'font_color': '#4ECDC4',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'right',
            'start': 2.0,
            'duration': 1.5,
            'animation': 'slide_in',
            'slide_direction': 'right'
        },
        {
            'text': "CENTER",
            'font_size': 48,
            'font_color': '#FFE66D',
            'stroke_color': 'black',
            'stroke_width': 2,
            'position': 'center',
            'start': 3.5,
            'duration': 1.5,
            'animation': 'direct'  # Direct appearance
        }
    ]
    
    positioning_result = text_generator.create_text_sequence(video, positioning_tests)
    
    output_path_1 = "outputs_test/enhanced_positioning.mp4"
    print(f"💾 Saving positioning test: {output_path_1}")
    text_generator.save_video(positioning_result, output_path_1)
    
    # Demo 2: New Animation Types
    print("\n🌟 Demo 2: New Animation Types")
    
    animation_demos = [
        {
            'text': "TYPEWRITER EFFECT",
            'font': 'Courier-Bold',
            'font_size': 36,
            'font_color': '#00FF00',
            'stroke_color': 'black',
            'stroke_width': 1,
            'position': 'top',
            'start': 0.5,
            'duration': 3.0,
            'animation': 'typewriter',
            'animation_duration': 2.0,
            'easing': 'linear'
        },
        {
            'text': "SCALING FROM INFINITE!",
            'font': 'Impact',
            'font_size': 42,
            'font_color': '#FF00FF',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': 'center',
            'start': 2.0,
            'duration': 3.0,
            'animation': 'scale_in',
            'scale_from': 20.0,  # Simulating "infinite"
            'animation_duration': 1.5,
            'easing': 'bounce'
        },
        {
            'text': "FADE FROM BOTTOM",
            'font': 'Georgia-Bold',
            'font_size': 38,
            'font_color': '#FFA500',
            'stroke_color': 'black',
            'stroke_width': 2,
            'position': 'bottom',
            'start': 4.0,
            'duration': 2.5,
            'animation': 'fade_directional',
            'fade_direction': 'bottom',
            'animation_duration': 1.0,
            'easing': 'ease_out'
        }
    ]
    
    animation_result = text_generator.create_text_sequence(video, animation_demos)
    
    output_path_2 = "outputs_test/enhanced_animations.mp4"
    print(f"💾 Saving animation demos: {output_path_2}")
    text_generator.save_video(animation_result, output_path_2)
    
    # Demo 3: Advanced Scaling Animations
    print("\n🎯 Demo 3: Advanced Scaling Effects")
    
    scaling_demos = [
        {
            'text': "WORD SCALING WAVE",
            'font': 'Arial-Black',
            'font_size': 44,
            'font_color': '#8A2BE2',
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': ('center', '30%'),
            'start': 1.0,
            'duration': 3.0,
            'animation': 'word_scale',
            'scale_from': 5.0,
            'animation_duration': 2.0,
            'easing': 'bounce'
        },
        {
            'text': "LETTER ELASTIC BOUNCE",
            'font': 'Verdana-Bold',
            'font_size': 36,
            'font_color': '#DC143C',
            'stroke_color': 'yellow',
            'stroke_width': 2,
            'position': ('center', '70%'),
            'start': 3.0,
            'duration': 3.0,
            'animation': 'letter_scale',
            'scale_from': 8.0,
            'animation_duration': 2.5,
            'easing': 'elastic'
        }
    ]
    
    scaling_result = text_generator.create_text_sequence(video, scaling_demos)
    
    output_path_3 = "outputs_test/enhanced_scaling.mp4"
    print(f"💾 Saving scaling demos: {output_path_3}")
    text_generator.save_video(scaling_result, output_path_3)
    
    # Demo 4: Different Fonts and Directional Fades
    print("\n🎨 Demo 4: Font Variety & Directional Fades")
    
    font_demos = [
        {
            'text': "FROM TOP",
            'font': 'Bebas Neue',  # Will fallback to available font
            'font_size': 50,
            'font_color': '#FF1493',
            'position': ('center', '20%'),
            'start': 0.5,
            'duration': 2.0,
            'animation': 'fade_directional',
            'fade_direction': 'top',
            'animation_duration': 1.0
        },
        {
            'text': "FROM LEFT",
            'font': 'Montserrat',  # Will fallback to available font
            'font_size': 45,
            'font_color': '#32CD32',
            'position': ('left', 'center'),
            'start': 1.5,
            'duration': 2.0,
            'animation': 'fade_directional',
            'fade_direction': 'left',
            'animation_duration': 1.0
        },
        {
            'text': "FROM RIGHT",
            'font': 'Roboto',  # Will fallback to available font
            'font_size': 45,
            'font_color': '#1E90FF',
            'position': ('right', 'center'),
            'start': 2.5,
            'duration': 2.0,
            'animation': 'fade_directional',
            'fade_direction': 'right',
            'animation_duration': 1.0
        },
        {
            'text': "DIRECT APPEAR",
            'font': 'Impact',
            'font_size': 52,
            'font_color': '#FFD700',
            'stroke_color': 'black',
            'stroke_width': 3,
            'position': 'bottom',
            'start': 5.0,
            'duration': 2.0,
            'animation': 'direct'  # No animation, direct appearance
        }
    ]
    
    font_result = text_generator.create_text_sequence(video, font_demos)
    
    output_path_4 = "outputs_test/enhanced_fonts_fades.mp4"
    print(f"💾 Saving font & fade demos: {output_path_4}")
    text_generator.save_video(font_result, output_path_4)
    
    # Demo 5: Complex combined effects
    print("\n🚀 Demo 5: Complex Combined Effects")
    
    complex_config = {
        'font': 'Arial-Black',
        'font_size': 56,
        'font_color': '#FF6347',
        'stroke_color': 'white',
        'stroke_width': 3,
        'background': True,
        'bg_color': '#000080',
        'bg_opacity': 0.8,
        'bg_padding': (30, 15),
        'position': 'center',
        'start': 1.0,
        'duration': 4.0,
        'animation': 'scale_in',
        'scale_from': 15.0,
        'animation_duration': 2.0,
        'easing': 'elastic',
        'fade_in': 0.3,
        'fade_out': 0.5,
        'video_saturation': 0.6,
        'video_brightness': 0.7
    }
    
    complex_result = text_generator.apply_text_overlay(
        video,
        "AMAZING EFFECTS!",
        complex_config
    )
    
    output_path_5 = "outputs_test/enhanced_complex.mp4"
    print(f"💾 Saving complex effects demo: {output_path_5}")
    text_generator.save_video(complex_result, output_path_5)
    
    print("\n✅ All enhanced demos completed!")
    print("📁 Generated files:")
    demo_files = [
        output_path_1, output_path_2, output_path_3, 
        output_path_4, output_path_5
    ]
    
    for path in demo_files:
        filename = os.path.basename(path)
        if os.path.exists(path):
            size_mb = os.path.getsize(path) / (1024 * 1024)
            print(f"   ✅ {filename}: {size_mb:.2f} MB")
        else:
            print(f"   ❌ {filename}: Failed to create")
    
    print("\n🎉 Enhanced TextGenerator is ready!")
    print("📚 Available animations:")
    animations = [
        'direct', 'slide_in', 'zoom_in', 'scale_in', 'typewriter',
        'fade_directional', 'word_scale', 'letter_scale'
    ]
    for anim in animations:
        print(f"   • {anim}")
    
    print("\n🎨 Available easing functions:")
    for easing in text_generator.easing_functions.keys():
        print(f"   • {easing}")


if __name__ == "__main__":
    main()