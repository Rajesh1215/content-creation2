#!/usr/bin/env python3
"""
Font System Demo: Enhanced TextGenerator with Font Management
============================================================

This script demonstrates the complete font management system including:
- Font downloading and installation
- Font categorization and selection
- High-quality font usage in video overlays
- Font preview generation
"""

import vid_lib
import os
import time

def main():
    """Demonstrate the enhanced font system."""
    
    print("🔤 Enhanced Font System Demo")
    print("=" * 60)
    
    # Initialize TextGenerator with font system
    print("🚀 Initializing TextGenerator with font management...")
    text_generator = vid_lib.TextGenerator(auto_setup_fonts=True)
    
    # Give the font system time to initialize
    time.sleep(2)
    
    # Show font system information
    print("\n📊 Font System Information:")
    font_info = text_generator.get_font_info()
    print(f"   📁 Fonts directory: {font_info['fonts_directory']}")
    print(f"   📝 Total fonts available: {len(font_info['available_fonts'])}")
    print(f"   🎨 Font categories: {list(font_info['font_categories'].keys())}")
    
    # Show available fonts by category
    print("\n🎯 Available Fonts by Category:")
    for category, fonts in font_info['font_categories'].items():
        print(f"   {category}: {len(fonts)} fonts")
        if fonts:
            print(f"      Examples: {', '.join(fonts[:3])}...")
    
    # Create font preview
    print("\n🖼️ Creating font preview...")
    preview_path = text_generator.create_font_preview()
    if preview_path and os.path.exists(preview_path):
        print(f"✅ Font preview created: {preview_path}")
    
    # Load test video
    input_video = "input_vids/vid1.mp4"
    if not os.path.exists(input_video):
        print(f"❌ Test video not found: {input_video}")
        return
    
    video = text_generator.load_video(input_video)
    print(f"\n📹 Test video loaded: {video.size}, duration: {video.duration:.2f}s")
    
    # Demo 1: Display fonts showcase
    print("\n🎨 Demo 1: Display Fonts Showcase")
    
    display_fonts = text_generator.get_available_fonts('display')[:3]
    if not display_fonts:
        display_fonts = ['Impact', 'Arial-Black', 'Bebas Neue']
    
    display_demos = []
    for i, font_name in enumerate(display_fonts):
        display_demos.append({
            'text': f"{font_name.upper()} DISPLAY",
            'font': font_name,
            'font_size': 52,
            'font_color': '#FF6B6B',
            'stroke_color': 'white',
            'stroke_width': 3,
            'position': ('center', f"{20 + i * 25}%"),
            'start': 0.5 + i * 0.5,
            'duration': 2.0,
            'animation': 'scale_in',
            'scale_from': 8.0,
            'easing': 'bounce'
        })
    
    if display_demos:
        display_result = text_generator.create_text_sequence(video, display_demos)
        output_path_1 = "outputs_test/font_display_showcase.mp4"
        print(f"💾 Saving display fonts demo: {output_path_1}")
        text_generator.save_video(display_result, output_path_1)
    
    # Demo 2: Sans-serif fonts for clean text
    print("\n✨ Demo 2: Sans-Serif Fonts")
    
    sans_fonts = text_generator.get_available_fonts('sans_serif')[:3]
    if not sans_fonts:
        sans_fonts = ['Arial', 'Helvetica', 'Verdana']
    
    sans_demos = []
    for i, font_name in enumerate(sans_fonts):
        sans_demos.append({
            'text': f"Clean {font_name} Typography",
            'font': font_name,
            'font_size': 44,
            'font_color': '#4ECDC4',
            'stroke_color': 'black',
            'stroke_width': 2,
            'background': True,
            'bg_color': 'black',
            'bg_opacity': 0.7,
            'bg_padding': (20, 10),
            'position': ('center', f"{25 + i * 20}%"),
            'start': 1.0 + i * 1.0,
            'duration': 2.5,
            'animation': 'slide_in',
            'slide_direction': 'left',
            'fade_in': 0.3
        })
    
    if sans_demos:
        sans_result = text_generator.create_text_sequence(video, sans_demos)
        output_path_2 = "outputs_test/font_sans_serif_showcase.mp4"
        print(f"💾 Saving sans-serif fonts demo: {output_path_2}")
        text_generator.save_video(sans_result, output_path_2)
    
    # Demo 3: Decorative fonts for impact
    print("\n🎪 Demo 3: Decorative Fonts")
    
    decorative_fonts = text_generator.get_available_fonts('decorative')[:2]
    if not decorative_fonts:
        decorative_fonts = ['Comic Sans MS', 'Impact']
    
    decorative_demos = []
    for i, font_name in enumerate(decorative_fonts):
        decorative_demos.append({
            'text': f"CREATIVE {font_name.split()[0].upper()}",
            'font': font_name,
            'font_size': 48,
            'font_color': '#FFD700',
            'stroke_color': '#8B0000',
            'stroke_width': 3,
            'position': ('center', f"{30 + i * 40}%"),
            'start': 1.5 + i * 1.5,
            'duration': 3.0,
            'animation': 'word_scale',
            'scale_from': 6.0,
            'animation_duration': 2.0,
            'easing': 'elastic',
            'video_saturation': 0.8
        })
    
    if decorative_demos:
        decorative_result = text_generator.create_text_sequence(video, decorative_demos)
        output_path_3 = "outputs_test/font_decorative_showcase.mp4"
        print(f"💾 Saving decorative fonts demo: {output_path_3}")
        text_generator.save_video(decorative_result, output_path_3)
    
    # Demo 4: Mixed fonts with different styles
    print("\n🌈 Demo 4: Mixed Font Styles")
    
    all_available = text_generator.get_available_fonts()
    selected_fonts = all_available[:4] if len(all_available) >= 4 else all_available
    
    mixed_demos = []
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    animations = ['typewriter', 'scale_in', 'slide_in', 'direct']
    
    for i, font_name in enumerate(selected_fonts):
        mixed_demos.append({
            'text': f"Font: {font_name}",
            'font': font_name,
            'font_size': 36,
            'font_color': colors[i % len(colors)],
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': ('center', f"{15 + i * 20}%"),
            'start': 0.5 + i * 1.0,
            'duration': 2.5,
            'animation': animations[i % len(animations)],
            'animation_duration': 1.0,
            'fade_in': 0.2,
            'fade_out': 0.3
        })
    
    if mixed_demos:
        mixed_result = text_generator.create_text_sequence(video, mixed_demos)
        output_path_4 = "outputs_test/font_mixed_showcase.mp4"
        print(f"💾 Saving mixed fonts demo: {output_path_4}")
        text_generator.save_video(mixed_result, output_path_4)
    
    # Summary
    print("\n✅ Font System Demo Complete!")
    
    demo_files = [
        ("font_display_showcase.mp4", "Display fonts with scaling animation"),
        ("font_sans_serif_showcase.mp4", "Clean sans-serif fonts with backgrounds"),
        ("font_decorative_showcase.mp4", "Creative decorative fonts with effects"),
        ("font_mixed_showcase.mp4", "Mixed font styles and animations")
    ]
    
    print("\n📁 Generated Demo Files:")
    for filename, description in demo_files:
        filepath = f"outputs_test/{filename}"
        if os.path.exists(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"   ✅ {filename}: {size_mb:.2f} MB - {description}")
        else:
            print(f"   ❌ {filename}: Not created - {description}")
    
    # Font system summary
    print(f"\n🎉 Font System Ready!")
    print(f"📊 Summary:")
    print(f"   • Total fonts available: {len(font_info['available_fonts'])}")
    print(f"   • Display fonts: {len(font_info['font_categories']['display'])}")
    print(f"   • Sans-serif fonts: {len(font_info['font_categories']['sans_serif'])}")
    print(f"   • Decorative fonts: {len(font_info['font_categories']['decorative'])}")
    print(f"   • Font preview: {preview_path}")
    
    # Usage tips
    print(f"\n💡 Usage Tips:")
    print(f"   • Use display fonts for headlines and impact text")
    print(f"   • Use sans-serif fonts for clean, readable text")
    print(f"   • Use decorative fonts sparingly for creative emphasis")
    print(f"   • Combine fonts with animations for engaging overlays")
    print(f"   • Check font preview image to see all available options")


def install_additional_fonts():
    """Install additional font categories."""
    
    print("\n🔤 Installing Additional Fonts")
    print("=" * 40)
    
    text_generator = vid_lib.TextGenerator(auto_setup_fonts=False)
    
    # Install all font categories
    categories = ['display', 'sans_serif', 'serif', 'monospace', 'handwriting', 'decorative']
    
    print("📥 Installing comprehensive font collection...")
    results = text_generator.install_fonts(categories, force_reinstall=False)
    
    print("\n📊 Installation Results:")
    total_installed = 0
    for category, fonts in results.items():
        print(f"   {category}: {len(fonts)} fonts")
        total_installed += len(fonts)
    
    print(f"\n✅ Installed {total_installed} fonts across {len(categories)} categories")
    
    # Create comprehensive preview
    preview_path = text_generator.create_font_preview("outputs_test/all_fonts_preview.png")
    print(f"🖼️ Comprehensive font preview: {preview_path}")


if __name__ == "__main__":
    """Run the font system demonstration."""
    
    try:
        main()
        
        # Optionally install additional fonts
        install_more = input("\n❓ Install additional font categories? (y/n): ").lower().strip()
        if install_more == 'y':
            install_additional_fonts()
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🏁 Font system demo completed!")