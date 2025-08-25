#!/usr/bin/env python3
"""
Final Font Showcase
==================

This script creates a comprehensive showcase of all working macOS fonts
with the TextGenerator, demonstrating various styles and animations.
"""

import vid_lib
import os
import json

def load_available_fonts():
    """Load the available fonts configuration."""
    
    config_path = "outputs_test/standard_macos_fonts_config.json"
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return json.load(f)['available_fonts']
    else:
        # Fallback fonts
        return {
            'display': ['Impact'],
            'sans_serif': ['Helvetica', 'Arial', 'Geneva', 'Verdana'],
            'serif': ['Times New Roman', 'Georgia', 'Baskerville'],
            'monospace': ['Monaco', 'Courier New'],
            'decorative': ['Papyrus', 'Comic Sans MS']
        }

def create_comprehensive_font_demo():
    """Create a comprehensive demo showcasing all font categories."""
    
    print("🎬 Creating Comprehensive Font Showcase")
    print("=" * 50)
    
    # Load available fonts
    available_fonts = load_available_fonts()
    
    # Initialize TextGenerator
    text_generator = vid_lib.TextGenerator()
    
    # Load test video
    input_video = "input_vids/vid1.mp4"
    if not os.path.exists(input_video):
        print(f"❌ Test video not found: {input_video}")
        return
    
    video = text_generator.load_video(input_video)
    print(f"📹 Video loaded: {video.size}, duration: {video.duration:.2f}s")
    
    # Create category showcases
    demos = []
    
    # 1. Display Fonts Demo
    print("\n🎯 Creating Display Fonts Demo")
    if available_fonts['display']:
        for i, font in enumerate(available_fonts['display']):
            demos.append({
                'text': f"IMPACT HEADLINES",
                'font': font,
                'font_size': 64,
                'font_color': '#FF6B6B',
                'stroke_color': 'white',
                'stroke_width': 4,
                'position': 'center',
                'start': 0.5 + i * 0.5,
                'duration': 3.0,
                'animation': 'scale_in',
                'scale_from': 15.0,
                'animation_duration': 1.5,
                'easing': 'bounce'
            })
    
    # 2. Sans-Serif Fonts Demo
    print("✨ Creating Sans-Serif Fonts Demo")
    sans_fonts = available_fonts['sans_serif'][:3]  # Use first 3
    for i, font in enumerate(sans_fonts):
        demos.append({
            'text': f"Clean {font} Typography",
            'font': font,
            'font_size': 48,
            'font_color': '#4ECDC4',
            'stroke_color': 'black',
            'stroke_width': 2,
            'background': True,
            'bg_color': 'black',
            'bg_opacity': 0.8,
            'bg_padding': (25, 12),
            'position': ('center', f"{20 + i * 15}%"),
            'start': 2.0 + i * 1.5,
            'duration': 3.0,
            'animation': 'slide_in',
            'slide_direction': 'left',
            'animation_duration': 1.0,
            'fade_in': 0.3
        })
    
    # 3. Serif Fonts Demo
    print("📖 Creating Serif Fonts Demo")
    serif_fonts = available_fonts['serif'][:2]  # Use first 2
    for i, font in enumerate(serif_fonts):
        demos.append({
            'text': f"Elegant {font} Style",
            'font': font,
            'font_size': 44,
            'font_color': '#8B4513',
            'stroke_color': '#F5DEB3',
            'stroke_width': 2,
            'background': True,
            'bg_color': '#F5F5DC',
            'bg_opacity': 0.9,
            'bg_padding': (30, 15),
            'position': ('center', f"{30 + i * 25}%"),
            'start': 6.0 + i * 2.0,
            'duration': 3.5,
            'animation': 'typewriter',
            'animation_duration': 2.0,
            'fade_in': 0.5
        })
    
    # 4. Monospace Fonts Demo
    print("💻 Creating Monospace Fonts Demo")
    mono_fonts = available_fonts['monospace'][:2]
    for i, font in enumerate(mono_fonts):
        demos.append({
            'text': f"CODE_STYLE_{font.upper()}",
            'font': font,
            'font_size': 38,
            'font_color': '#00FF00',
            'stroke_color': 'black',
            'stroke_width': 1,
            'background': True,
            'bg_color': '#000000',
            'bg_opacity': 0.9,
            'bg_padding': (20, 10),
            'position': ('center', f"{40 + i * 20}%"),
            'start': 10.0 + i * 1.5,
            'duration': 3.0,
            'animation': 'typewriter',
            'animation_duration': 1.5,
            'easing': 'linear'
        })
    
    # 5. Decorative Fonts Demo
    print("🎨 Creating Decorative Fonts Demo")
    decorative_fonts = available_fonts['decorative'][:2]
    for i, font in enumerate(decorative_fonts):
        demos.append({
            'text': f"Creative {font}!",
            'font': font,
            'font_size': 46,
            'font_color': '#FFD700',
            'stroke_color': '#8B0000',
            'stroke_width': 3,
            'position': ('center', f"{50 + i * 20}%"),
            'start': 13.0 + i * 2.0,
            'duration': 3.5,
            'animation': 'word_scale',
            'scale_from': 8.0,
            'animation_duration': 2.0,
            'easing': 'elastic',
            'video_saturation': 0.8
        })
    
    # Create the final video
    print(f"\n🔄 Processing {len(demos)} text overlays...")
    result = text_generator.create_text_sequence(video, demos)
    
    output_path = "outputs_test/comprehensive_font_showcase.mp4"
    print(f"💾 Saving comprehensive showcase: {output_path}")
    text_generator.save_video(result, output_path)
    
    if os.path.exists(output_path):
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"✅ Comprehensive showcase created: {size_mb:.2f} MB")
        return output_path
    
    return None

def create_practical_examples():
    """Create practical examples for different use cases."""
    
    print("\n💼 Creating Practical Use Case Examples")
    print("=" * 50)
    
    available_fonts = load_available_fonts()
    text_generator = vid_lib.TextGenerator()
    
    input_video = "input_vids/vid1.mp4"
    video = text_generator.load_video(input_video)
    
    examples = [
        # YouTube Title Style
        {
            'name': 'YouTube Title',
            'config': {
                'text': "AMAZING TUTORIAL!",
                'font': available_fonts['display'][0] if available_fonts['display'] else 'Impact',
                'font_size': 58,
                'font_color': '#FF0000',
                'stroke_color': 'white',
                'stroke_width': 4,
                'background': True,
                'bg_color': 'black',
                'bg_opacity': 0.8,
                'position': 'top',
                'start': 1.0,
                'duration': 3.0,
                'animation': 'scale_in',
                'scale_from': 10.0
            }
        },
        
        # Professional Lower Third
        {
            'name': 'Lower Third',
            'config': {
                'text': "Professional Presentation",
                'font': available_fonts['sans_serif'][0] if available_fonts['sans_serif'] else 'Helvetica',
                'font_size': 36,
                'font_color': 'white',
                'background': True,
                'bg_color': '#2C3E50',
                'bg_opacity': 0.9,
                'bg_padding': (30, 12),
                'position': ('center', '80%'),
                'start': 2.5,
                'duration': 4.0,
                'animation': 'slide_in',
                'slide_direction': 'left'
            }
        },
        
        # Quote Style
        {
            'name': 'Elegant Quote',
            'config': {
                'text': '"Inspiration comes from within"',
                'font': available_fonts['serif'][0] if available_fonts['serif'] else 'Times New Roman',
                'font_size': 42,
                'font_color': '#2C3E50',
                'background': True,
                'bg_color': '#ECF0F1',
                'bg_opacity': 0.95,
                'bg_padding': (40, 20),
                'position': 'center',
                'start': 4.0,
                'duration': 4.0,
                'animation': 'typewriter',
                'animation_duration': 2.5
            }
        },
        
        # Code/Tech Style
        {
            'name': 'Tech/Code',
            'config': {
                'text': "console.log('Hello World');",
                'font': available_fonts['monospace'][0] if available_fonts['monospace'] else 'Monaco',
                'font_size': 32,
                'font_color': '#00FF41',
                'background': True,
                'bg_color': '#0D1117',
                'bg_opacity': 0.95,
                'bg_padding': (25, 15),
                'position': ('center', '70%'),
                'start': 6.0,
                'duration': 3.5,
                'animation': 'typewriter',
                'animation_duration': 2.0
            }
        }
    ]
    
    # Create individual examples
    for example in examples:
        demo_video = text_generator.apply_text_overlay(video, 
                                                     example['config']['text'], 
                                                     example['config'])
        
        output_path = f"outputs_test/example_{example['name'].lower().replace(' ', '_')}.mp4"
        text_generator.save_video(demo_video, output_path)
        
        if os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            print(f"✅ {example['name']} example: {size_mb:.2f} MB")

def generate_usage_summary():
    """Generate a final usage summary."""
    
    available_fonts = load_available_fonts()
    
    summary = f"""
🎬 macOS TextGenerator Font System - Complete Setup
==================================================

✅ SUCCESSFULLY CONFIGURED: {sum(len(fonts) for fonts in available_fonts.values())} Working Fonts

📊 AVAILABLE FONTS BY CATEGORY:

🎯 DISPLAY FONTS ({len(available_fonts['display'])} fonts):
   Perfect for: Headlines, titles, impact text
   Available: {', '.join(available_fonts['display'])}

✨ SANS-SERIF FONTS ({len(available_fonts['sans_serif'])} fonts):
   Perfect for: Clean text, subtitles, modern look
   Available: {', '.join(available_fonts['sans_serif'])}

📖 SERIF FONTS ({len(available_fonts['serif'])} fonts):
   Perfect for: Elegant text, quotes, traditional look
   Available: {', '.join(available_fonts['serif'])}

💻 MONOSPACE FONTS ({len(available_fonts['monospace'])} fonts):
   Perfect for: Code, technical content, typewriter effect
   Available: {', '.join(available_fonts['monospace'])}

🎨 DECORATIVE FONTS ({len(available_fonts['decorative'])} fonts):
   Perfect for: Creative projects, artistic text
   Available: {', '.join(available_fonts['decorative'])}

🚀 QUICK START EXAMPLES:

# Basic text overlay
import vid_lib

tg = vid_lib.TextGenerator()
video = tg.load_video("input.mp4")

# Impact headline
config = {{
    'font': 'Impact',
    'font_size': 64,
    'font_color': '#FF6B6B',
    'stroke_color': 'white',
    'animation': 'scale_in'
}}

result = tg.apply_text_overlay(video, "AMAZING!", config)
tg.save_video(result, "output.mp4")

📁 GENERATED FILES:
• comprehensive_font_showcase.mp4 - All fonts demo
• standard_macos_fonts_preview.png - Font preview image
• example_*.mp4 - Practical use case examples
• macos_font_usage_guide.txt - Detailed usage guide

🎉 YOUR TEXTGENERATOR IS READY FOR PROFESSIONAL VIDEO OVERLAYS!
"""
    
    return summary

def main():
    """Main function to create the final showcase."""
    
    print("🎬 Final Font Showcase Creation")
    print("=" * 60)
    
    # Create comprehensive demo
    comprehensive_demo = create_comprehensive_font_demo()
    
    # Create practical examples
    create_practical_examples()
    
    # Generate summary
    summary = generate_usage_summary()
    
    # Save summary
    summary_path = "outputs_test/final_font_system_summary.txt"
    with open(summary_path, 'w') as f:
        f.write(summary)
    
    # Final report
    print(f"\n" + "=" * 60)
    print("🎉 FINAL FONT SYSTEM SETUP COMPLETE!")
    print("=" * 60)
    
    print(summary)
    
    print(f"📄 Complete summary saved to: {summary_path}")
    
    # List all generated files
    print(f"\n📁 ALL GENERATED FILES:")
    output_files = [
        "comprehensive_font_showcase.mp4",
        "standard_macos_fonts_demo.mp4", 
        "standard_macos_fonts_preview.png",
        "standard_macos_fonts_config.json",
        "macos_font_usage_guide.txt",
        "final_font_system_summary.txt"
    ]
    
    for filename in output_files:
        filepath = f"outputs_test/{filename}"
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            if filename.endswith('.mp4'):
                size_str = f"{size / (1024*1024):.2f} MB"
            elif filename.endswith('.png'):
                size_str = f"{size / 1024:.1f} KB"
            else:
                size_str = f"{size} bytes"
            print(f"   ✅ {filename}: {size_str}")
        else:
            print(f"   ❌ {filename}: Not found")

if __name__ == "__main__":
    main()