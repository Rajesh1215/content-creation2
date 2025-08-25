#!/usr/bin/env python3
"""
Manual Font Installer
=====================

Since automatic font downloading has limitations, this script provides:
1. Instructions for manually downloading fonts
2. A local font installer for downloaded font files
3. System font discovery and utilization
4. Font recommendations for video overlays
"""

import vid_lib
import os
from pathlib import Path
import shutil
import platform

def get_system_fonts():
    """Discover fonts available on the current system."""
    
    print("🔍 Discovering System Fonts")
    print("=" * 40)
    
    system_type = platform.system()
    font_paths = []
    
    if system_type == "Darwin":  # macOS
        font_dirs = [
            "/System/Library/Fonts",
            "/Library/Fonts", 
            os.path.expanduser("~/Library/Fonts")
        ]
    elif system_type == "Windows":
        font_dirs = [
            "C:/Windows/Fonts",
            os.path.expanduser("~/AppData/Local/Microsoft/Windows/Fonts")
        ]
    else:  # Linux
        font_dirs = [
            "/usr/share/fonts",
            "/usr/local/share/fonts",
            os.path.expanduser("~/.fonts"),
            os.path.expanduser("~/.local/share/fonts")
        ]
    
    discovered_fonts = []
    
    for font_dir in font_dirs:
        if os.path.exists(font_dir):
            for root, dirs, files in os.walk(font_dir):
                for file in files:
                    if file.lower().endswith(('.ttf', '.otf')):
                        font_path = os.path.join(root, file)
                        font_name = os.path.splitext(file)[0]
                        discovered_fonts.append((font_name, font_path))
    
    print(f"✅ Discovered {len(discovered_fonts)} system fonts")
    
    # Show some examples
    print("\n📝 System Font Examples:")
    for i, (name, path) in enumerate(discovered_fonts[:10]):
        print(f"   • {name}")
    
    if len(discovered_fonts) > 10:
        print(f"   ... and {len(discovered_fonts) - 10} more")
    
    return discovered_fonts

def install_local_fonts(font_directory: str):
    """Install fonts from a local directory."""
    
    print(f"\n📁 Installing Fonts from: {font_directory}")
    print("=" * 50)
    
    if not os.path.exists(font_directory):
        print(f"❌ Directory not found: {font_directory}")
        return []
    
    # Initialize font manager
    text_generator = vid_lib.TextGenerator(auto_setup_fonts=False)
    installed_fonts = []
    
    # Find font files
    font_files = []
    for ext in ['*.ttf', '*.otf']:
        font_files.extend(Path(font_directory).rglob(ext))
    
    if not font_files:
        print("❌ No font files found in directory")
        return []
    
    print(f"📦 Found {len(font_files)} font files")
    
    # Create fonts directory in project
    project_fonts_dir = text_generator.font_manager.fonts_dir
    project_fonts_dir.mkdir(exist_ok=True)
    
    # Copy and register fonts
    for font_file in font_files:
        try:
            # Copy to project fonts directory
            dest_file = project_fonts_dir / font_file.name
            shutil.copy2(font_file, dest_file)
            
            # Register font
            font_name = font_file.stem
            text_generator.font_manager.installed_fonts[font_name] = str(dest_file)
            installed_fonts.append(font_name)
            
            print(f"   ✅ Installed: {font_name}")
            
        except Exception as e:
            print(f"   ❌ Failed to install {font_file.name}: {e}")
    
    print(f"\n✅ Successfully installed {len(installed_fonts)} fonts")
    return installed_fonts

def create_font_recommendations():
    """Create a list of recommended fonts for video overlays."""
    
    recommendations = {
        "🎯 Best Free Fonts for Video Overlays": {
            "Display/Headline Fonts": [
                "Bebas Neue - Bold, condensed, great for titles",
                "Oswald - Strong, readable display font", 
                "Anton - Heavy, impactful headlines",
                "Archivo Black - Bold, modern display",
                "Fjalla One - Condensed, powerful headlines"
            ],
            "Sans-Serif Fonts": [
                "Roboto - Clean, modern, highly readable",
                "Open Sans - Friendly, readable, versatile",
                "Lato - Humanist, warm, professional",
                "Montserrat - Elegant, geometric styling",
                "Source Sans Pro - Clean, Adobe's open source"
            ],
            "Serif Fonts": [
                "Playfair Display - Elegant, high contrast",
                "Merriweather - Designed for screens",
                "Crimson Text - Classic, readable serif",
                "Libre Baskerville - Traditional, elegant",
                "Source Serif Pro - Modern serif design"
            ],
            "Decorative/Creative": [
                "Lobster - Script, playful headlines",
                "Pacifico - Brush script, casual feel",
                "Cinzel - Classical, carved style",
                "Orbitron - Futuristic, sci-fi style",
                "Kalam - Handwritten, informal style"
            ]
        },
        
        "📥 Where to Download": {
            "Google Fonts": "https://fonts.google.com - Free, high-quality fonts",
            "Font Squirrel": "https://www.fontsquirrel.com - Commercial-use free fonts",
            "Adobe Fonts": "https://fonts.adobe.com - With Creative Cloud subscription",
            "DaFont": "https://www.dafont.com - Large collection, check licenses",
            "1001 Fonts": "https://www.1001fonts.com - Various free fonts"
        },
        
        "💡 Video Overlay Tips": [
            "Choose fonts with good contrast against video backgrounds",
            "Use bold weights for better readability at small sizes",
            "Limit to 2-3 fonts per video for consistency",
            "Test fonts at the size they'll appear in the video",
            "Consider your audience - formal vs casual content",
            "Ensure fonts support all characters you need",
            "Check font licensing for commercial use"
        ]
    }
    
    print("\n" + "=" * 60)
    print("🎨 FONT RECOMMENDATIONS FOR VIDEO OVERLAYS")
    print("=" * 60)
    
    for section, content in recommendations.items():
        print(f"\n{section}")
        print("-" * len(section))
        
        if isinstance(content, dict):
            for subsection, items in content.items():
                print(f"\n  {subsection}:")
                for item in items:
                    print(f"    • {item}")
        elif isinstance(content, list):
            for item in content:
                print(f"  • {item}")
    
    return recommendations

def demonstrate_current_fonts():
    """Demonstrate text overlays with currently available fonts."""
    
    print("\n🎬 Demonstrating Current Font Capabilities")
    print("=" * 50)
    
    # Initialize text generator
    text_generator = vid_lib.TextGenerator()
    
    # Get available fonts
    available_fonts = text_generator.get_available_fonts()
    print(f"📝 Available fonts: {len(available_fonts)}")
    
    # Load test video
    input_video = "input_vids/vid1.mp4"
    if not os.path.exists(input_video):
        print(f"❌ Test video not found: {input_video}")
        return
    
    video = text_generator.load_video(input_video)
    
    # Create demonstration with available fonts
    demo_fonts = available_fonts[:5]  # Use first 5 available fonts
    
    font_demos = []
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    
    for i, font_name in enumerate(demo_fonts):
        font_demos.append({
            'text': f"Font: {font_name}",
            'font': font_name,
            'font_size': 42,
            'font_color': colors[i % len(colors)],
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': ('center', f"{15 + i * 15}%"),
            'start': 0.5 + i * 1.0,
            'duration': 2.5,
            'animation': 'scale_in',
            'scale_from': 5.0,
            'easing': 'bounce'
        })
    
    # Create video
    result = text_generator.create_text_sequence(video, font_demos)
    output_path = "outputs_test/current_fonts_demo.mp4"
    
    print(f"💾 Creating demo: {output_path}")
    text_generator.save_video(result, output_path)
    
    if os.path.exists(output_path):
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"✅ Demo created: {size_mb:.2f} MB")
    
    return output_path

def main():
    """Main function to run font system setup."""
    
    print("🔤 Manual Font System Setup")
    print("=" * 50)
    
    # 1. Discover system fonts
    system_fonts = get_system_fonts()
    
    # 2. Show recommendations
    create_font_recommendations()
    
    # 3. Ask about local font installation
    print(f"\n❓ Do you have a directory with TTF/OTF font files to install? (y/n): ", end="")
    install_local = input().lower().strip()
    
    if install_local == 'y':
        font_dir = input("📁 Enter the path to your fonts directory: ").strip()
        if font_dir:
            install_local_fonts(font_dir)
    
    # 4. Demonstrate current capabilities
    print(f"\n🎬 Creating demonstration with available fonts...")
    demo_path = demonstrate_current_fonts()
    
    # 5. Summary
    print(f"\n✅ Font System Setup Complete!")
    print(f"📊 Summary:")
    
    text_generator = vid_lib.TextGenerator()
    font_info = text_generator.get_font_info()
    
    print(f"   • System fonts discovered: {len(system_fonts)}")
    print(f"   • Fonts available for use: {len(font_info['available_fonts'])}")
    print(f"   • Demo video created: {demo_path}")
    print(f"   • Font preview: {text_generator.create_font_preview()}")
    
    print(f"\n💡 Next Steps:")
    print(f"   1. Download recommended fonts from Google Fonts")
    print(f"   2. Place TTF/OTF files in a directory")
    print(f"   3. Run this script again to install them")
    print(f"   4. Use font names in your video overlay configs")
    
    print(f"\n🚀 Your TextGenerator is ready to create amazing video overlays!")

if __name__ == "__main__":
    main()