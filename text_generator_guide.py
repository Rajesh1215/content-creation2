#!/usr/bin/env python3
"""
TextGenerator Complete Usage Guide
=================================

This guide demonstrates all features of the enhanced TextGenerator module.
"""

import vid_lib
import os

def demonstrate_all_features():
    """Complete demonstration of TextGenerator features."""
    
    print("🎬 TextGenerator Complete Feature Guide")
    print("=" * 60)
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    print("📊 Feature Overview:")
    print(f"   🔤 Available fonts: {len(text_generator.default_fonts)}")
    print(f"   🎨 Easing functions: {len(text_generator.easing_functions)}")
    print(f"   🎞️ Output FPS: {text_generator.output_fps}")
    
    print("\n🎯 Available Animation Types:")
    animations = [
        ('direct', 'No animation, text appears immediately'),
        ('slide_in', 'Text slides in from specified direction'),
        ('zoom_in', 'Text zooms in from small to normal size'),
        ('scale_in', 'Text scales from large/infinite to normal size'),
        ('typewriter', 'Text appears character by character'),
        ('fade_directional', 'Text fades in from specified direction'),
        ('word_scale', 'Words scale down with wave effect'),
        ('letter_scale', 'Letters scale down with elastic effect')
    ]
    
    for anim, desc in animations:
        print(f"   • {anim}: {desc}")
    
    print("\n🎨 Available Easing Functions:")
    for easing in text_generator.easing_functions.keys():
        print(f"   • {easing}")
    
    print("\n📍 Position Options:")
    positions = [
        ('center', 'Center of the video'),
        ('top', 'Top center with margin'),
        ('bottom', 'Bottom center with margin'),
        ('left', 'Left side vertically centered'),
        ('right', 'Right side vertically centered'),
        ('(x, y)', 'Custom pixel coordinates'),
        ('("50%", "25%")', 'Percentage-based positioning'),
        ('("center", 100)', 'Mixed positioning (center x, 100px y)')
    ]
    
    for pos, desc in positions:
        print(f"   • {pos}: {desc}")
    
    print("\n🔤 Font Examples:")
    font_categories = {
        'Standard': ['Arial', 'Arial-Bold', 'Helvetica', 'Times-Roman'],
        'Display': ['Impact', 'Georgia-Bold', 'Verdana-Bold'],
        'Monospace': ['Courier', 'Courier-Bold'],
        'Modern': ['Montserrat', 'Roboto', 'Open Sans', 'Lato']
    }
    
    for category, fonts in font_categories.items():
        print(f"   {category}: {', '.join(fonts[:3])}...")

def show_configuration_examples():
    """Show comprehensive configuration examples."""
    
    print("\n" + "=" * 60)
    print("📚 CONFIGURATION EXAMPLES")
    print("=" * 60)
    
    # Basic text overlay
    print("\n🔹 Basic Text Overlay:")
    basic_config = {
        'font_size': 48,
        'font_color': 'white',
        'stroke_color': 'black',
        'stroke_width': 2,
        'position': 'center',
        'duration': 3.0
    }
    print_config(basic_config)
    
    # Advanced styling
    print("\n🔹 Advanced Styling with Background:")
    advanced_config = {
        'font': 'Impact',
        'font_size': 56,
        'font_color': '#FFD700',
        'stroke_color': 'black',
        'stroke_width': 3,
        'background': True,
        'bg_color': '#000080',
        'bg_opacity': 0.8,
        'bg_padding': (25, 15),
        'position': ('center', '20%'),
        'fade_in': 0.5,
        'fade_out': 0.5
    }
    print_config(advanced_config)
    
    # Animation examples
    print("\n🔹 Typewriter Animation:")
    typewriter_config = {
        'font': 'Courier-Bold',
        'font_size': 40,
        'font_color': '#00FF00',
        'animation': 'typewriter',
        'animation_duration': 2.0,
        'easing': 'linear'
    }
    print_config(typewriter_config)
    
    print("\n🔹 Scaling from Infinite:")
    scale_config = {
        'font': 'Arial-Black',
        'font_size': 52,
        'font_color': '#FF6347',
        'animation': 'scale_in',
        'scale_from': 20.0,  # Simulates "infinite"
        'animation_duration': 1.5,
        'easing': 'bounce'
    }
    print_config(scale_config)
    
    print("\n🔹 Word Scaling Wave Effect:")
    word_scale_config = {
        'font_size': 48,
        'font_color': '#8A2BE2',
        'animation': 'word_scale',
        'scale_from': 5.0,
        'animation_duration': 2.0,
        'easing': 'elastic'
    }
    print_config(word_scale_config)
    
    print("\n🔹 Video Background Effects:")
    video_effects_config = {
        'font_size': 50,
        'font_color': 'white',
        'position': 'center',
        'video_saturation': 0.6,  # Desaturate background
        'video_brightness': 0.7,  # Darken background
        'video_blur': 3  # Blur background
    }
    print_config(video_effects_config)

def print_config(config_dict):
    """Helper function to print configuration nicely."""
    for key, value in config_dict.items():
        print(f"        '{key}': {repr(value)},")

def show_usage_examples():
    """Show practical usage examples."""
    
    print("\n" + "=" * 60)
    print("💡 USAGE EXAMPLES")
    print("=" * 60)
    
    print("""
🔹 Basic Usage:
    import vid_lib
    
    tg = vid_lib.TextGenerator()
    video = tg.load_video("input.mp4")
    
    config = {
        'font_size': 48,
        'font_color': 'yellow',
        'position': 'center',
        'duration': 3.0
    }
    
    result = tg.apply_text_overlay(video, "Hello World!", config)
    tg.save_video(result, "output.mp4")

🔹 Multiple Texts:
    text_sequence = [
        {
            'text': "Chapter 1",
            'font_size': 64,
            'position': 'top',
            'start': 0.5,
            'duration': 2.0
        },
        {
            'text': "The Beginning",
            'font_size': 48,
            'position': 'center',
            'start': 2.0,
            'duration': 3.0,
            'animation': 'scale_in'
        }
    ]
    
    result = tg.create_text_sequence(video, text_sequence)

🔹 Convenience Functions:
    vid_lib.text_generator.create_simple_text_overlay(
        video_path="input.mp4",
        text="Subscribe!",
        output_path="output.mp4",
        font_size=56,
        position='bottom'
    )
    
    vid_lib.text_generator.create_animated_text_overlay(
        video_path="input.mp4",
        text="Amazing Content!",
        output_path="output.mp4",
        animation='slide_in',
        slide_direction='left'
    )
""")

def main():
    """Run the complete feature guide."""
    
    demonstrate_all_features()
    show_configuration_examples()
    show_usage_examples()
    
    print("\n" + "=" * 60)
    print("✅ TEXTGENERATOR READY FOR USE!")
    print("=" * 60)
    
    print("""
🎉 Your TextGenerator module is now fully enhanced with:

✅ POSITIONING: Fixed left/right positioning + all position options
✅ FONTS: 44+ fonts including modern and creative options  
✅ ANIMATIONS: 8 different animation types with easing functions
✅ SCALING: Infinite-to-normal scaling with word/letter effects
✅ TYPEWRITER: Character-by-character text reveal
✅ DIRECTIONAL: Fade and slide animations from all directions
✅ STYLING: Colors, backgrounds, strokes, shadows
✅ EFFECTS: Video saturation, brightness, blur control
✅ CONVENIENCE: Simple functions for quick text overlays

📁 Generated test files in outputs_test/:
   • quick_positioning.mp4 (positioning fix demo)
   • quick_animations.mp4 (new animation types)
   • quick_scaling.mp4 (advanced scaling effects)
   • And more advanced examples available!

🚀 Start creating amazing text overlays for your videos!
""")

if __name__ == "__main__":
    main()