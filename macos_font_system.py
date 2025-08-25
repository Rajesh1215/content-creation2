#!/usr/bin/env python3
"""
macOS Font System Discovery and Integration
===========================================

This script discovers and integrates macOS system fonts with the TextGenerator,
creating proper font previews and enabling high-quality text overlays.
"""

import vid_lib
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json

def discover_macos_fonts():
    """Discover all available fonts on macOS using system tools."""
    
    print("🍎 Discovering macOS System Fonts")
    print("=" * 50)
    
    # Use macOS system tools to get font list
    try:
        # Get font families using fc-list (if available) or system_profiler
        result = subprocess.run(['fc-list', ':outline', '-f', '%{family}\n'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            font_families = list(set(result.stdout.strip().split('\n')))
            font_families = [f.strip() for f in font_families if f.strip()]
            print(f"✅ Found {len(font_families)} font families using fc-list")
        else:
            # Fallback to common macOS fonts
            font_families = get_common_macos_fonts()
            print(f"📝 Using common macOS fonts: {len(font_families)} families")
            
    except FileNotFoundError:
        # fc-list not available, use common macOS fonts
        font_families = get_common_macos_fonts()
        print(f"📝 Using common macOS fonts: {len(font_families)} families")
    
    # Test which fonts actually work
    working_fonts = []
    print("\n🧪 Testing fonts for compatibility...")
    
    for font_family in font_families[:50]:  # Test first 50 to avoid timeout
        if test_font_rendering(font_family):
            working_fonts.append(font_family)
            print(f"   ✅ {font_family}")
        else:
            print(f"   ❌ {font_family} (not working)")
    
    print(f"\n✅ Found {len(working_fonts)} working fonts")
    return working_fonts

def get_common_macos_fonts():
    """Get list of common macOS fonts that are likely to be available."""
    
    return [
        # System fonts
        'SF Pro Display', 'SF Pro Text', 'SF Mono', 
        'Helvetica Neue', 'Helvetica', 'Arial',
        
        # Classic fonts
        'Times New Roman', 'Times', 'Georgia',
        'Courier New', 'Courier', 'Monaco',
        'Verdana', 'Tahoma', 'Geneva',
        
        # Display fonts
        'Impact', 'Futura', 'Avenir', 'Avenir Next',
        'Optima', 'Gill Sans', 'Trebuchet MS',
        
        # Creative fonts
        'Papyrus', 'Chalkduster', 'Bradley Hand',
        'Marker Felt', 'Comic Sans MS', 'Zapfino',
        
        # Professional fonts
        'Minion Pro', 'Myriad Pro', 'Adobe Garamond Pro',
        'Baskerville', 'Didot', 'Bodoni 72',
        
        # Modern fonts
        'San Francisco', 'Roboto', 'Open Sans',
        'Lato', 'Montserrat', 'Source Sans Pro'
    ]

def test_font_rendering(font_name):
    """Test if a font can be rendered properly."""
    
    try:
        # Try to create a small test image with the font
        img = Image.new('RGB', (100, 30), 'white')
        draw = ImageDraw.Draw(img)
        
        # Try to load the font
        try:
            font = ImageFont.truetype(font_name, 16)
        except:
            # Try with .ttf extension
            try:
                font = ImageFont.truetype(f"{font_name}.ttf", 16)
            except:
                return False
        
        # Try to render text
        draw.text((5, 5), "Test", font=font, fill='black')
        return True
        
    except Exception:
        return False

def create_macos_font_preview(working_fonts, output_path):
    """Create a comprehensive font preview image for macOS fonts."""
    
    print(f"\n🖼️ Creating macOS font preview: {output_path}")
    
    # Calculate image dimensions
    fonts_per_column = 3
    font_height = 80
    font_width = 350
    margin = 20
    header_height = 60
    
    rows = (len(working_fonts) + fonts_per_column - 1) // fonts_per_column
    
    img_width = fonts_per_column * font_width + (fonts_per_column + 1) * margin
    img_height = header_height + rows * font_height + (rows + 1) * margin
    
    # Create image
    img = Image.new('RGB', (img_width, img_height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw header
    try:
        header_font = ImageFont.truetype('Arial', 24)
        draw.text((margin, 20), "Available macOS Fonts for Video Overlays", 
                 font=header_font, fill='black')
    except:
        draw.text((margin, 20), "Available macOS Fonts for Video Overlays", fill='black')
    
    # Draw fonts
    x, y = margin, header_height + margin
    sample_text = "Video Text Overlay"
    
    for i, font_name in enumerate(working_fonts):
        try:
            # Try different font loading methods
            font = None
            for size in [18, 16, 14]:
                try:
                    font = ImageFont.truetype(font_name, size)
                    break
                except:
                    try:
                        font = ImageFont.truetype(f"{font_name}.ttf", size)
                        break
                    except:
                        continue
            
            if font:
                # Draw font name
                draw.text((x, y), f"{font_name}:", font=font, fill='blue')
                # Draw sample text
                draw.text((x, y + 25), sample_text, font=font, fill='black')
            else:
                # Fallback to default font
                draw.text((x, y), f"{font_name}: {sample_text}", fill='black')
                
        except Exception as e:
            # Fallback rendering
            draw.text((x, y), f"{font_name}: {sample_text}", fill='red')
        
        # Move to next position
        x += font_width
        if (i + 1) % fonts_per_column == 0:
            x = margin
            y += font_height
    
    # Save image
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path)
    
    # Check file size
    file_size = os.path.getsize(output_path)
    print(f"✅ Font preview created: {output_path} ({file_size:,} bytes)")
    
    return output_path

def integrate_macos_fonts_with_textgenerator(working_fonts):
    """Integrate discovered fonts with the TextGenerator."""
    
    print(f"\n🔗 Integrating {len(working_fonts)} fonts with TextGenerator")
    
    # Initialize TextGenerator without auto font setup
    text_generator = vid_lib.TextGenerator(auto_setup_fonts=False)
    
    # Manually add discovered fonts to the font manager
    for font_name in working_fonts:
        # Add to font manager's installed fonts
        text_generator.font_manager.installed_fonts[font_name] = font_name
        
        # Categorize fonts
        font_lower = font_name.lower()
        if any(word in font_lower for word in ['mono', 'courier', 'monaco']):
            text_generator.font_manager.font_categories['monospace'].append(font_name)
        elif any(word in font_lower for word in ['impact', 'futura', 'avenir', 'display']):
            text_generator.font_manager.font_categories['display'].append(font_name)
        elif any(word in font_lower for word in ['times', 'georgia', 'baskerville', 'didot']):
            text_generator.font_manager.font_categories['serif'].append(font_name)
        elif any(word in font_lower for word in ['comic', 'marker', 'brush', 'chalkduster']):
            text_generator.font_manager.font_categories['decorative'].append(font_name)
        else:
            text_generator.font_manager.font_categories['sans_serif'].append(font_name)
    
    print("✅ Fonts integrated with TextGenerator")
    return text_generator

def create_macos_font_demo(text_generator, working_fonts):
    """Create a demo video showcasing macOS fonts."""
    
    print(f"\n🎬 Creating macOS Font Demo Video")
    
    # Load test video
    input_video = "input_vids/vid1.mp4"
    if not os.path.exists(input_video):
        print(f"❌ Test video not found: {input_video}")
        return None
    
    video = text_generator.load_video(input_video)
    
    # Select best fonts for demo
    demo_fonts = []
    
    # Add different categories
    categories = ['display', 'sans_serif', 'serif', 'decorative', 'monospace']
    for category in categories:
        cat_fonts = text_generator.font_manager.font_categories[category]
        if cat_fonts:
            demo_fonts.append(cat_fonts[0])  # Take first font from each category
    
    # If we don't have enough categorized fonts, add some common ones
    if len(demo_fonts) < 5:
        common_fonts = ['Helvetica Neue', 'Impact', 'Georgia', 'SF Pro Display', 'Monaco']
        for font in common_fonts:
            if font in working_fonts and font not in demo_fonts:
                demo_fonts.append(font)
                if len(demo_fonts) >= 5:
                    break
    
    # Create demo sequence
    font_demos = []
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    animations = ['scale_in', 'slide_in', 'typewriter', 'word_scale', 'direct']
    
    for i, font_name in enumerate(demo_fonts[:5]):
        font_demos.append({
            'text': f"macOS Font: {font_name}",
            'font': font_name,
            'font_size': 42,
            'font_color': colors[i % len(colors)],
            'stroke_color': 'white',
            'stroke_width': 2,
            'position': ('center', f"{15 + i * 15}%"),
            'start': 0.5 + i * 1.2,
            'duration': 3.0,
            'animation': animations[i % len(animations)],
            'animation_duration': 1.0,
            'easing': 'bounce'
        })
    
    # Create video
    result = text_generator.create_text_sequence(video, font_demos)
    output_path = "outputs_test/macos_fonts_demo.mp4"
    
    print(f"💾 Saving demo: {output_path}")
    text_generator.save_video(result, output_path)
    
    if os.path.exists(output_path):
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"✅ Demo created: {size_mb:.2f} MB")
        return output_path
    
    return None

def save_font_list(working_fonts, output_file):
    """Save the working fonts list to a JSON file."""
    
    font_data = {
        'system': 'macOS',
        'total_fonts': len(working_fonts),
        'fonts': working_fonts,
        'categories': {
            'display': [f for f in working_fonts if any(w in f.lower() for w in ['impact', 'futura', 'avenir', 'display'])],
            'sans_serif': [f for f in working_fonts if any(w in f.lower() for w in ['helvetica', 'arial', 'sf', 'verdana'])],
            'serif': [f for f in working_fonts if any(w in f.lower() for w in ['times', 'georgia', 'baskerville', 'didot'])],
            'monospace': [f for f in working_fonts if any(w in f.lower() for w in ['mono', 'courier', 'monaco'])],
            'decorative': [f for f in working_fonts if any(w in f.lower() for w in ['comic', 'marker', 'brush', 'chalkduster'])]
        }
    }
    
    with open(output_file, 'w') as f:
        json.dump(font_data, f, indent=2)
    
    print(f"💾 Font list saved to: {output_file}")

def main():
    """Main function to set up macOS font system."""
    
    print("🍎 macOS Font System Setup")
    print("=" * 60)
    
    # 1. Discover macOS fonts
    working_fonts = discover_macos_fonts()
    
    if not working_fonts:
        print("❌ No working fonts found!")
        return
    
    # 2. Create proper font preview
    preview_path = "outputs_test/macos_fonts_preview.png"
    create_macos_font_preview(working_fonts, preview_path)
    
    # 3. Integrate with TextGenerator
    text_generator = integrate_macos_fonts_with_textgenerator(working_fonts)
    
    # 4. Create demo video
    demo_path = create_macos_font_demo(text_generator, working_fonts)
    
    # 5. Save font list
    save_font_list(working_fonts, "outputs_test/macos_fonts.json")
    
    # 6. Summary
    print(f"\n✅ macOS Font System Setup Complete!")
    print(f"📊 Summary:")
    print(f"   • Working fonts found: {len(working_fonts)}")
    print(f"   • Font preview: {preview_path}")
    if demo_path:
        print(f"   • Demo video: {demo_path}")
    print(f"   • Font list: outputs_test/macos_fonts.json")
    
    # Show font categories
    font_info = text_generator.get_font_info()
    print(f"\n🎨 Font Categories:")
    for category, fonts in font_info['font_categories'].items():
        if fonts:
            print(f"   {category}: {len(fonts)} fonts - {', '.join(fonts[:3])}...")
    
    print(f"\n💡 Usage Examples:")
    print(f"   # Use in TextGenerator")
    print(f"   config = {{'font': 'Helvetica Neue', 'font_size': 48}}")
    print(f"   config = {{'font': 'Impact', 'font_size': 64}}")
    print(f"   config = {{'font': 'SF Pro Display', 'font_size': 52}}")
    
    print(f"\n🚀 Your macOS fonts are ready for video overlays!")

if __name__ == "__main__":
    main()