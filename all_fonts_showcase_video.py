#!/usr/bin/env python3
"""
All Fonts Showcase Video
=======================

This script creates a comprehensive video showcasing ALL available fonts
with different animations, styles, and effects to demonstrate their capabilities.
"""

import vid_lib
import os
import json

def load_all_available_fonts():
    """Load all available fonts from the configuration."""
    
    # Try to load from the standard config first
    config_path = "outputs_test/standard_macos_fonts_config.json"
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            data = json.load(f)
            return data['available_fonts']
    
    # Fallback to discovered fonts
    fallback_path = "outputs_test/macos_fonts.json"
    if os.path.exists(fallback_path):
        with open(fallback_path, 'r') as f:
            data = json.load(f)
            # Convert to categorized format
            fonts = data.get('fonts', [])
            return {
                'display': [f for f in fonts if 'Impact' in f],
                'sans_serif': [f for f in fonts if any(w in f for w in ['Helvetica', 'Arial', 'Geneva', 'Verdana', 'Trebuchet'])],
                'serif': [f for f in fonts if any(w in f for w in ['Times', 'Georgia', 'Baskerville'])],
                'monospace': [f for f in fonts if any(w in f for w in ['Monaco', 'Courier', 'Menlo'])],
                'decorative': [f for f in fonts if any(w in f for w in ['Papyrus', 'Comic', 'Chalkduster', 'Zapfino'])]
            }
    
    # Final fallback - standard fonts
    return {
        'display': ['Impact'],
        'sans_serif': ['Helvetica', 'Arial', 'Geneva', 'Verdana', 'Trebuchet MS', 'Avenir'],
        'serif': ['Times New Roman', 'Times', 'Georgia', 'Baskerville', 'Didot', 'Palatino'],
        'monospace': ['Monaco', 'Courier', 'Courier New', 'Menlo'],
        'decorative': ['Papyrus', 'Chalkduster', 'Comic Sans MS', 'Zapfino']
    }

def create_comprehensive_font_showcase():
    """Create a video showcasing ALL fonts with varied animations and styles."""
    
    print("🎬 Creating Comprehensive All Fonts Showcase")
    print("=" * 60)
    
    # Load all available fonts
    all_fonts = load_all_available_fonts()
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    # Load base video
    input_video = "input_vids/vid1.mp4"
    if not os.path.exists(input_video):
        print(f"❌ Video file not found: {input_video}")
        return None
    
    video = text_generator.load_video(input_video)
    print(f"📹 Base video: {video.size}, duration: {video.duration:.2f}s")
    
    # Create extended video by looping
    extended_duration = 60.0  # 60 seconds for comprehensive showcase
    loop_count = int(extended_duration / video.duration) + 1
    
    print(f"🔄 Creating extended video ({extended_duration}s) by looping {loop_count} times")
    
    # Create looped video clips
    video_clips = [video] * loop_count
    from moviepy.editor import concatenate_videoclips
    extended_video = concatenate_videoclips(video_clips)
    extended_video = extended_video.subclip(0, extended_duration)
    
    # Count total fonts
    total_fonts = sum(len(fonts) for fonts in all_fonts.values())
    print(f"📝 Total fonts to showcase: {total_fonts}")
    
    # Create showcase sequence
    font_demos = []
    current_time = 0.5
    
    # Color palettes for different categories
    color_schemes = {
        'display': ['#FF6B6B', '#FF4757', '#FF3838', '#FF2E63'],
        'sans_serif': ['#4ECDC4', '#45B7D1', '#3867D6', '#4834D4'],
        'serif': ['#8B4513', '#A0522D', '#CD853F', '#DEB887'],
        'monospace': ['#00FF41', '#39FF14', '#32CD32', '#7FFF00'],
        'decorative': ['#FFD700', '#FFA500', '#FF8C00', '#FF6347']
    }
    
    animations = ['scale_in', 'slide_in', 'typewriter', 'word_scale', 'zoom_in', 'direct', 'letter_scale']
    slide_directions = ['left', 'right', 'up', 'down']
    easing_functions = ['bounce', 'elastic', 'ease_out', 'ease_in_out', 'back']
    
    # Showcase each category
    for category, fonts in all_fonts.items():
        if not fonts:
            continue
            
        print(f"\n🎨 Processing {category} fonts: {len(fonts)} fonts")
        colors = color_schemes.get(category, ['#FFFFFF'])
        
        # Category title
        font_demos.append({
            'text': f"{category.upper().replace('_', '-')} FONTS",
            'font': 'Impact' if category == 'display' else fonts[0],
            'font_size': 56,
            'font_color': colors[0],
            'stroke_color': 'white',
            'stroke_width': 3,
            'background': True,
            'bg_color': 'black',
            'bg_opacity': 0.9,
            'bg_padding': (30, 15),
            'position': 'center',
            'start': current_time,
            'duration': 2.5,
            'animation': 'scale_in',
            'scale_from': 8.0,
            'animation_duration': 1.0,
            'easing': 'bounce'
        })
        current_time += 3.0
        
        # Showcase each font in the category
        for i, font_name in enumerate(fonts):
            color = colors[i % len(colors)]
            animation = animations[i % len(animations)]
            easing = easing_functions[i % len(easing_functions)]
            
            # Create different text samples for variety
            text_samples = [
                f"{font_name}",
                f"Beautiful {font_name}",
                f"{font_name} Typography",
                f"Amazing {font_name} Style",
                f"{font_name} Font"
            ]
            
            text_sample = text_samples[i % len(text_samples)]
            
            # Determine font size based on category
            if category == 'display':
                font_size = 52
            elif category == 'decorative':
                font_size = 44
            else:
                font_size = 42
            
            # Create font demo configuration
            config = {
                'text': text_sample,
                'font': font_name,
                'font_size': font_size,
                'font_color': color,
                'stroke_color': 'white' if color != '#FFFFFF' else 'black',
                'stroke_width': 2,
                'position': ('center', f"{25 + (i % 3) * 25}%"),
                'start': current_time,
                'duration': 3.5,
                'animation': animation,
                'animation_duration': min(1.5, 3.5 * 0.4),
                'easing': easing,
                'fade_in': 0.2,
                'fade_out': 0.3
            }
            
            # Add background for better readability on some fonts
            if category in ['monospace', 'decorative'] or i % 2 == 0:
                config.update({
                    'background': True,
                    'bg_color': 'black' if color != '#000000' else 'white',
                    'bg_opacity': 0.7,
                    'bg_padding': (20, 8)
                })
            
            # Special handling for specific animations
            if animation == 'scale_in':
                config['scale_from'] = 6.0 + (i % 3) * 2.0
            elif animation == 'slide_in':
                config['slide_direction'] = slide_directions[i % len(slide_directions)]
            elif animation == 'word_scale':
                config['scale_from'] = 4.0 + (i % 2) * 2.0
            
            # Add video effects occasionally for variety
            if i % 4 == 0:
                config.update({
                    'video_saturation': 0.7,
                    'video_brightness': 0.8
                })
            
            font_demos.append(config)
            current_time += 2.8  # Slight overlap for smooth transitions
            
            print(f"   ✅ {font_name} - {animation} animation")
        
        # Add a pause between categories
        current_time += 1.0
    
    # Add final summary slide
    font_demos.append({
        'text': f"🎉 {total_fonts} AMAZING FONTS!",
        'font': 'Impact',
        'font_size': 48,
        'font_color': '#FFD700',
        'stroke_color': 'black',
        'stroke_width': 3,
        'background': True,
        'bg_color': '#2C3E50',
        'bg_opacity': 0.9,
        'bg_padding': (40, 20),
        'position': 'center',
        'start': current_time,
        'duration': 4.0,
        'animation': 'scale_in',
        'scale_from': 10.0,
        'animation_duration': 2.0,
        'easing': 'bounce',
        'fade_in': 0.5,
        'fade_out': 1.0
    })
    
    print(f"\n🔄 Processing {len(font_demos)} text overlays...")
    print(f"⏱️ Total video duration: {current_time + 4:.1f} seconds")
    
    # Create the final video
    result = text_generator.create_text_sequence(extended_video, font_demos)
    
    # Trim to actual needed duration
    final_duration = current_time + 4
    result = result.subclip(0, min(final_duration, extended_duration))
    
    # Save the video
    output_path = "outputs_test/ALL_FONTS_SHOWCASE.mp4"
    print(f"\n💾 Saving comprehensive font showcase: {output_path}")
    text_generator.save_video(result, output_path)
    
    if os.path.exists(output_path):
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"✅ ALL FONTS SHOWCASE created: {size_mb:.2f} MB")
        print(f"⏱️ Video duration: {final_duration:.1f} seconds")
        return output_path
    
    return None

def create_font_summary():
    """Create a summary of all showcased fonts."""
    
    all_fonts = load_all_available_fonts()
    
    summary = "🎬 ALL FONTS SHOWCASE VIDEO SUMMARY\n"
    summary += "=" * 50 + "\n\n"
    
    total_fonts = 0
    for category, fonts in all_fonts.items():
        if fonts:
            summary += f"🎨 {category.upper().replace('_', '-')} FONTS ({len(fonts)}):\n"
            for font in fonts:
                summary += f"   • {font}\n"
                total_fonts += 1
            summary += "\n"
    
    summary += f"📊 TOTAL FONTS SHOWCASED: {total_fonts}\n\n"
    summary += "🎯 FEATURES DEMONSTRATED:\n"
    summary += "   • All available font families\n"
    summary += "   • Multiple animation types per font\n"
    summary += "   • Different color schemes by category\n"
    summary += "   • Various text styling options\n"
    summary += "   • Background and video effects\n"
    summary += "   • Professional typography examples\n\n"
    summary += "🚀 Perfect for choosing fonts for your video projects!"
    
    return summary

def main():
    """Main function to create the all fonts showcase."""
    
    print("🎬 ALL FONTS SHOWCASE VIDEO CREATOR")
    print("=" * 60)
    
    # Load available fonts and show summary
    all_fonts = load_all_available_fonts()
    total_fonts = sum(len(fonts) for fonts in all_fonts.values())
    
    print(f"📊 Fonts to showcase: {total_fonts} total")
    for category, fonts in all_fonts.items():
        if fonts:
            print(f"   {category}: {len(fonts)} fonts")
    
    # Create the comprehensive showcase
    showcase_path = create_comprehensive_font_showcase()
    
    # Create and save summary
    summary = create_font_summary()
    summary_path = "outputs_test/ALL_FONTS_SHOWCASE_SUMMARY.txt"
    with open(summary_path, 'w') as f:
        f.write(summary)
    
    # Final report
    print(f"\n" + "=" * 60)
    print("🎉 ALL FONTS SHOWCASE COMPLETE!")
    print("=" * 60)
    
    if showcase_path:
        print(f"🎬 Showcase video: {showcase_path}")
        size_mb = os.path.getsize(showcase_path) / (1024 * 1024)
        print(f"📦 File size: {size_mb:.2f} MB")
    
    print(f"📄 Summary: {summary_path}")
    print(f"📝 Total fonts showcased: {total_fonts}")
    
    print(f"\n💡 This video demonstrates:")
    print(f"   • Every available font with different styles")
    print(f"   • Multiple animation types and effects")
    print(f"   • Professional typography examples")
    print(f"   • Color schemes optimized for each font category")
    
    print(f"\n🚀 Use this video to choose the perfect fonts for your projects!")

if __name__ == "__main__":
    main()