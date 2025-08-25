#!/usr/bin/env python3
"""
macOS Standard Fonts Setup
==========================

This script sets up the TextGenerator with standard macOS fonts that are
guaranteed to be available and work well for video overlays.
"""

import vid_lib
import os
from PIL import Image, ImageDraw, ImageFont
import json

def get_standard_macos_fonts():
    """Get list of standard macOS fonts that work reliably."""
    
    return {
        'display': [
            'Impact',
            'Futura-Bold', 
            'Avenir-Heavy',
            'HelveticaNeue-Bold',
            'Arial-BoldMT'
        ],
        'sans_serif': [
            'Helvetica',
            'Helvetica Neue',
            'Arial',
            'Avenir',
            'Geneva',
            'Verdana',
            'Trebuchet MS'
        ],
        'serif': [
            'Times New Roman',
            'Times',
            'Georgia',
            'Baskerville',
            'Didot',
            'Palatino'
        ],
        'monospace': [
            'Monaco',
            'Courier',
            'Courier New',
            'Menlo',
            'SF Mono'
        ],
        'decorative': [
            'Papyrus',
            'Chalkduster',
            'Marker Felt',
            'Bradley Hand',
            'Comic Sans MS',
            'Zapfino'
        ]
    }

def test_font_availability(fonts_dict):
    """Test which of the standard fonts are actually available."""
    
    print("🧪 Testing Standard macOS Fonts")
    print("=" * 40)
    
    available_fonts = {}
    total_tested = 0
    total_working = 0
    
    for category, fonts in fonts_dict.items():
        available_fonts[category] = []
        print(f"\n{category.upper()} FONTS:")
        
        for font_name in fonts:
            total_tested += 1
            if test_single_font(font_name):
                available_fonts[category].append(font_name)
                total_working += 1
                print(f"   ✅ {font_name}")
            else:
                print(f"   ❌ {font_name}")
    
    print(f"\n📊 Font Test Results: {total_working}/{total_tested} fonts working")
    return available_fonts

def test_single_font(font_name):
    """Test if a single font can be loaded and used."""
    
    try:
        # Try to create a test image with the font
        img = Image.new('RGB', (100, 30), 'white')
        draw = ImageDraw.Draw(img)
        
        # Try different ways to load the font
        font_attempts = [
            font_name,
            f"{font_name}.ttf",
            f"/System/Library/Fonts/{font_name}.ttf",
            f"/Library/Fonts/{font_name}.ttf"
        ]
        
        for attempt in font_attempts:
            try:
                font = ImageFont.truetype(attempt, 16)
                draw.text((5, 5), "Test", font=font, fill='black')
                return True
            except:
                continue
        
        return False
        
    except Exception:
        return False

def create_font_preview_standard(available_fonts, output_path):
    """Create a font preview with standard macOS fonts."""
    
    print(f"\n🖼️ Creating Standard macOS Font Preview")
    
    # Calculate layout
    font_height = 90
    font_width = 400
    margin = 20
    header_height = 80
    category_height = 40
    
    # Count total fonts and calculate image size
    total_fonts = sum(len(fonts) for fonts in available_fonts.values())
    categories = len(available_fonts)
    
    img_height = (header_height + 
                 categories * category_height + 
                 total_fonts * font_height + 
                 (categories + total_fonts + 2) * margin)
    img_width = font_width + 2 * margin
    
    # Create image
    img = Image.new('RGB', (img_width, img_height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw header
    y = margin
    try:
        header_font = ImageFont.truetype('Arial', 28)
        draw.text((margin, y), "Standard macOS Fonts", font=header_font, fill='navy')
        y += 35
        subheader_font = ImageFont.truetype('Arial', 16)
        draw.text((margin, y), "Ready for Video Text Overlays", font=subheader_font, fill='gray')
    except:
        draw.text((margin, y), "Standard macOS Fonts", fill='navy')
        draw.text((margin, y + 25), "Ready for Video Text Overlays", fill='gray')
    
    y += header_height
    
    # Draw fonts by category
    sample_text = "Video Text Sample"
    
    for category, fonts in available_fonts.items():
        if not fonts:
            continue
            
        # Draw category header
        try:
            cat_font = ImageFont.truetype('Arial-Bold', 20)
            draw.text((margin, y), f"{category.upper()}:", font=cat_font, fill='darkblue')
        except:
            draw.text((margin, y), f"{category.upper()}:", fill='darkblue')
        
        y += category_height
        
        # Draw fonts in category
        for font_name in fonts:
            try:
                # Try to load the actual font
                font = None
                font_attempts = [font_name, f"{font_name}.ttf"]
                
                for attempt in font_attempts:
                    try:
                        font = ImageFont.truetype(attempt, 18)
                        break
                    except:
                        continue
                
                if font:
                    # Draw font name in smaller text
                    draw.text((margin, y), f"{font_name}:", fill='blue')
                    # Draw sample text in the actual font
                    draw.text((margin, y + 25), sample_text, font=font, fill='black')
                else:
                    # Fallback
                    draw.text((margin, y), f"{font_name}: {sample_text}", fill='red')
                    
            except Exception:
                draw.text((margin, y), f"{font_name}: {sample_text}", fill='red')
            
            y += font_height
        
        y += margin
    
    # Save image
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, quality=95)
    
    file_size = os.path.getsize(output_path)
    print(f"✅ Font preview created: {output_path} ({file_size:,} bytes)")
    
    return output_path

def setup_textgenerator_with_standard_fonts(available_fonts):
    """Set up TextGenerator with the available standard fonts."""
    
    print(f"\n🔧 Setting up TextGenerator with Standard Fonts")
    
    # Create TextGenerator without auto setup
    text_generator = vid_lib.TextGenerator(auto_setup_fonts=False)
    
    # Clear existing font categories
    for category in text_generator.font_manager.font_categories:
        text_generator.font_manager.font_categories[category] = []
    
    # Add available fonts to the appropriate categories
    total_added = 0
    for category, fonts in available_fonts.items():
        for font_name in fonts:
            # Add to font manager
            text_generator.font_manager.installed_fonts[font_name] = font_name
            text_generator.font_manager.font_categories[category].append(font_name)
            total_added += 1
    
    print(f"✅ Added {total_added} fonts to TextGenerator")
    
    # Update the default fonts list
    all_fonts = []
    for fonts in available_fonts.values():
        all_fonts.extend(fonts)
    text_generator.default_fonts = all_fonts
    
    return text_generator

def create_standard_font_demo(text_generator, available_fonts):
    """Create a demo video showcasing the standard fonts."""
    
    print(f"\n🎬 Creating Standard Font Demo")
    
    # Load test video
    input_video = "input_vids/vid1.mp4"
    if not os.path.exists(input_video):
        print(f"❌ Test video not found: {input_video}")
        return None
    
    video = text_generator.load_video(input_video)
    
    # Select one font from each category
    demo_fonts = []
    for category, fonts in available_fonts.items():
        if fonts:
            demo_fonts.append((fonts[0], category))
    
    # Create demo sequence
    font_demos = []
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    animations = ['scale_in', 'slide_in', 'typewriter', 'word_scale', 'direct']
    
    for i, (font_name, category) in enumerate(demo_fonts):
        font_demos.append({
            'text': f"{category.title()}: {font_name}",
            'font': font_name,
            'font_size': 44,
            'font_color': colors[i % len(colors)],
            'stroke_color': 'white',
            'stroke_width': 2,
            'background': True,
            'bg_color': 'black',
            'bg_opacity': 0.7,
            'bg_padding': (20, 10),
            'position': ('center', f"{15 + i * 15}%"),
            'start': 0.5 + i * 1.5,
            'duration': 3.0,
            'animation': animations[i % len(animations)],
            'animation_duration': 1.2,
            'easing': 'bounce',
            'fade_in': 0.3,
            'fade_out': 0.3
        })
    
    if not font_demos:
        print("❌ No fonts available for demo")
        return None
    
    # Create video
    result = text_generator.create_text_sequence(video, font_demos)
    output_path = "outputs_test/standard_macos_fonts_demo.mp4"
    
    print(f"💾 Saving demo: {output_path}")
    text_generator.save_video(result, output_path)
    
    if os.path.exists(output_path):
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"✅ Demo created: {size_mb:.2f} MB")
        return output_path
    
    return None

def create_usage_guide(available_fonts):
    """Create a comprehensive usage guide."""
    
    usage_guide = f"""
🎬 macOS TextGenerator Font Usage Guide
======================================

📊 AVAILABLE FONTS BY CATEGORY:
"""
    
    for category, fonts in available_fonts.items():
        if fonts:
            usage_guide += f"\n{category.upper()} ({len(fonts)} fonts):\n"
            for font in fonts:
                usage_guide += f"  • {font}\n"
    
    usage_guide += """
💡 USAGE EXAMPLES:

1. Basic Text Overlay:
   config = {
       'font': 'Helvetica Neue',
       'font_size': 48,
       'font_color': 'white',
       'stroke_color': 'black',
       'stroke_width': 2,
       'position': 'center'
   }

2. Impact Headlines:
   config = {
       'font': 'Impact',
       'font_size': 64,
       'font_color': '#FFD700',
       'stroke_color': 'black',
       'stroke_width': 3,
       'animation': 'scale_in',
       'scale_from': 10.0
   }

3. Elegant Serif Text:
   config = {
       'font': 'Georgia',
       'font_size': 42,
       'font_color': '#2C3E50',
       'background': True,
       'bg_color': 'white',
       'bg_opacity': 0.9
   }

4. Code/Tech Style:
   config = {
       'font': 'Monaco',
       'font_size': 36,
       'font_color': '#00FF00',
       'stroke_color': 'black',
       'animation': 'typewriter'
   }

🚀 QUICK START:
   import vid_lib
   
   tg = vid_lib.TextGenerator()
   video = tg.load_video("input.mp4")
   
   config = {'font': 'Impact', 'font_size': 56, 'font_color': 'yellow'}
   result = tg.apply_text_overlay(video, "Amazing Text!", config)
   tg.save_video(result, "output.mp4")
"""
    
    return usage_guide

def main():
    """Main function to set up standard macOS fonts."""
    
    print("🍎 Standard macOS Font Setup")
    print("=" * 50)
    
    # 1. Get standard font list
    standard_fonts = get_standard_macos_fonts()
    
    # 2. Test availability
    available_fonts = test_font_availability(standard_fonts)
    
    # 3. Create font preview
    preview_path = "outputs_test/standard_macos_fonts_preview.png"
    create_font_preview_standard(available_fonts, preview_path)
    
    # 4. Set up TextGenerator
    text_generator = setup_textgenerator_with_standard_fonts(available_fonts)
    
    # 5. Create demo video
    demo_path = create_standard_font_demo(text_generator, available_fonts)
    
    # 6. Save font configuration
    font_config = {
        'system': 'macOS',
        'available_fonts': available_fonts,
        'total_fonts': sum(len(fonts) for fonts in available_fonts.values())
    }
    
    config_path = "outputs_test/standard_macos_fonts_config.json"
    with open(config_path, 'w') as f:
        json.dump(font_config, f, indent=2)
    
    # 7. Create usage guide
    usage_guide = create_usage_guide(available_fonts)
    guide_path = "outputs_test/macos_font_usage_guide.txt"
    with open(guide_path, 'w') as f:
        f.write(usage_guide)
    
    # 8. Summary
    total_fonts = sum(len(fonts) for fonts in available_fonts.values())
    
    print(f"\n✅ Standard macOS Font Setup Complete!")
    print(f"📊 Summary:")
    print(f"   • Total working fonts: {total_fonts}")
    print(f"   • Font preview: {preview_path}")
    if demo_path:
        print(f"   • Demo video: {demo_path}")
    print(f"   • Font config: {config_path}")
    print(f"   • Usage guide: {guide_path}")
    
    print(f"\n🎨 Available by Category:")
    for category, fonts in available_fonts.items():
        if fonts:
            print(f"   {category}: {len(fonts)} fonts - {', '.join(fonts[:2])}...")
    
    print(f"\n🚀 Your TextGenerator is ready with high-quality macOS fonts!")
    print(f"💡 Use fonts like: {', '.join([fonts[0] for fonts in available_fonts.values() if fonts][:3])}")

if __name__ == "__main__":
    main()