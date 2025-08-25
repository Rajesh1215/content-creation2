"""
Font Manager Module
==================

This module handles font downloading, installation, and management for video text overlays.
Supports Google Fonts and custom font sources.

Features:
---------
1. Font Discovery and Download:
   - Google Fonts API integration
   - Custom font source support
   - Automatic font file management

2. Font Installation:
   - System font installation
   - Local font directory management
   - Font validation and testing

3. Font Categories:
   - Sans-serif, serif, monospace, display
   - Weight variations (light, regular, bold, black)
   - Style variations (normal, italic, condensed)

Author: Content Creation Library
Version: 1.0.0
"""

import os
import requests
import json
import zipfile
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import urllib.parse
from PIL import Image, ImageDraw, ImageFont
import platform


class FontManager:
    """
    Comprehensive font management system for video text overlays.
    """
    
    def __init__(self, fonts_dir: str = None):
        """
        Initialize the font manager.
        
        Args:
            fonts_dir (str): Directory to store downloaded fonts
        """
        # Set up directories
        self.base_dir = Path(__file__).parent.parent
        self.fonts_dir = Path(fonts_dir) if fonts_dir else self.base_dir / "fonts"
        self.fonts_dir.mkdir(exist_ok=True)
        
        # Google Fonts API (no key required for basic functionality)
        self.google_fonts_api = "https://www.googleapis.com/webfonts/v1/webfonts"
        self.google_fonts_download = "https://fonts.google.com/download?family="
        
        # Font database
        self.installed_fonts = {}
        self.font_categories = {
            'display': [],
            'sans_serif': [],
            'serif': [],
            'monospace': [],
            'handwriting': [],
            'decorative': []
        }
        
        # High-quality fonts for video overlays
        self.recommended_fonts = {
            'display': [
                'Bebas Neue', 'Oswald', 'Anton', 'Archivo Black', 'Black Ops One',
                'Fredoka One', 'Righteous', 'Bungee', 'Bangers', 'Creepster'
            ],
            'sans_serif': [
                'Roboto', 'Open Sans', 'Lato', 'Montserrat', 'Source Sans Pro',
                'Nunito', 'Poppins', 'Inter', 'Work Sans', 'Fira Sans'
            ],
            'serif': [
                'Playfair Display', 'Merriweather', 'Crimson Text', 'Libre Baskerville',
                'Cormorant Garamond', 'Lora', 'Source Serif Pro', 'EB Garamond'
            ],
            'monospace': [
                'Fira Code', 'Source Code Pro', 'JetBrains Mono', 'Roboto Mono',
                'Ubuntu Mono', 'Inconsolata', 'Space Mono', 'IBM Plex Mono'
            ],
            'handwriting': [
                'Dancing Script', 'Pacifico', 'Satisfy', 'Great Vibes', 'Amatic SC',
                'Kalam', 'Caveat', 'Indie Flower', 'Permanent Marker'
            ],
            'decorative': [
                'Lobster', 'Abril Fatface', 'Cinzel', 'Philosopher', 'Orbitron',
                'Russo One', 'Audiowide', 'Exo 2', 'Rajdhani', 'Kanit'
            ]
        }
        
        # Initialize font database
        self._scan_existing_fonts()
    
    def _scan_existing_fonts(self):
        """Scan for existing fonts in the fonts directory."""
        if not self.fonts_dir.exists():
            return
        
        for font_file in self.fonts_dir.glob("**/*.ttf"):
            font_name = font_file.stem
            self.installed_fonts[font_name] = str(font_file)
        
        for font_file in self.fonts_dir.glob("**/*.otf"):
            font_name = font_file.stem
            self.installed_fonts[font_name] = str(font_file)
    
    def get_google_fonts_list(self) -> Optional[List[Dict]]:
        """
        Fetch list of available Google Fonts.
        
        Returns:
            List of font dictionaries or None if failed
        """
        try:
            # Use a simple approach without API key
            # We'll use our curated list instead of API
            return None
        except Exception as e:
            print(f"⚠️ Could not fetch Google Fonts list: {e}")
            return None
    
    def download_font_from_google(self, font_name: str, variants: List[str] = None) -> bool:
        """
        Download a font from Google Fonts.
        
        Args:
            font_name (str): Name of the font to download
            variants (List[str]): Font variants to download (e.g., ['regular', 'bold'])
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            variants = variants or ['regular']
            
            # Create font directory
            font_dir = self.fonts_dir / font_name.replace(' ', '_')
            font_dir.mkdir(exist_ok=True)
            
            # Format font name for URL
            font_url_name = font_name.replace(' ', '+')
            
            # Try different download approaches
            success = False
            
            # Method 1: Direct download (works for many fonts)
            try:
                download_url = f"https://fonts.google.com/download?family={font_url_name}"
                response = requests.get(download_url, timeout=30)
                
                if response.status_code == 200:
                    zip_path = font_dir / f"{font_name}.zip"
                    
                    with open(zip_path, 'wb') as f:
                        f.write(response.content)
                    
                    # Extract ZIP file
                    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                        zip_ref.extractall(font_dir)
                    
                    # Remove ZIP file
                    zip_path.unlink()
                    
                    # Find TTF files and register them
                    for ttf_file in font_dir.glob("*.ttf"):
                        font_key = f"{font_name}-{ttf_file.stem.split('-')[-1] if '-' in ttf_file.stem else 'regular'}"
                        self.installed_fonts[font_key] = str(ttf_file)
                    
                    success = True
                    print(f"✅ Downloaded {font_name} from Google Fonts")
                    
            except Exception as e:
                print(f"⚠️ Method 1 failed for {font_name}: {e}")
            
            # Method 2: GitHub CDN (backup method)
            if not success:
                try:
                    # Many Google Fonts are available via GitHub
                    github_url = f"https://github.com/google/fonts/raw/main/ofl/{font_name.lower().replace(' ', '')}"
                    
                    for variant in variants:
                        variant_name = variant.replace('regular', '400').replace('bold', '700')
                        font_filename = f"{font_name.replace(' ', '')}-{variant_name}.ttf"
                        font_url = f"{github_url}/{font_filename}"
                        
                        response = requests.get(font_url, timeout=15)
                        if response.status_code == 200:
                            font_path = font_dir / font_filename
                            with open(font_path, 'wb') as f:
                                f.write(response.content)
                            
                            font_key = f"{font_name}-{variant}"
                            self.installed_fonts[font_key] = str(font_path)
                            success = True
                            print(f"✅ Downloaded {font_name} variant {variant}")
                
                except Exception as e:
                    print(f"⚠️ Method 2 failed for {font_name}: {e}")
            
            return success
            
        except Exception as e:
            print(f"❌ Failed to download {font_name}: {e}")
            return False
    
    def install_recommended_fonts(self, categories: List[str] = None, max_per_category: int = 5) -> Dict[str, List[str]]:
        """
        Install recommended fonts for video overlays.
        
        Args:
            categories (List[str]): Font categories to install
            max_per_category (int): Maximum fonts per category
        
        Returns:
            Dict with installation results per category
        """
        categories = categories or list(self.recommended_fonts.keys())
        results = {}
        
        print(f"🔤 Installing recommended fonts for video overlays...")
        print(f"📁 Font directory: {self.fonts_dir}")
        
        for category in categories:
            print(f"\n🎨 Installing {category} fonts...")
            results[category] = []
            
            fonts_to_install = self.recommended_fonts.get(category, [])[:max_per_category]
            
            for font_name in fonts_to_install:
                print(f"   📥 Downloading {font_name}...")
                
                # Check if already installed
                if any(font_name.replace(' ', '') in key for key in self.installed_fonts.keys()):
                    print(f"   ⏭️ {font_name} already installed")
                    results[category].append(font_name)
                    continue
                
                # Download variants
                variants = ['regular', 'bold'] if category != 'monospace' else ['regular']
                if self.download_font_from_google(font_name, variants):
                    results[category].append(font_name)
                else:
                    print(f"   ❌ Failed to download {font_name}")
        
        # Update font database
        self._scan_existing_fonts()
        self._categorize_fonts()
        
        return results
    
    def _categorize_fonts(self):
        """Categorize installed fonts by type."""
        for font_key, font_path in self.installed_fonts.items():
            font_name = font_key.split('-')[0]
            
            # Categorize based on known fonts
            categorized = False
            for category, fonts in self.recommended_fonts.items():
                if any(known_font.replace(' ', '').lower() in font_name.lower() for known_font in fonts):
                    self.font_categories[category].append(font_key)
                    categorized = True
                    break
            
            if not categorized:
                # Default categorization based on name patterns
                font_lower = font_name.lower()
                if any(word in font_lower for word in ['mono', 'code', 'console']):
                    self.font_categories['monospace'].append(font_key)
                elif any(word in font_lower for word in ['display', 'headline', 'title']):
                    self.font_categories['display'].append(font_key)
                elif any(word in font_lower for word in ['serif', 'times', 'garamond']):
                    self.font_categories['serif'].append(font_key)
                else:
                    self.font_categories['sans_serif'].append(font_key)
    
    def get_font_path(self, font_name: str, variant: str = 'regular') -> Optional[str]:
        """
        Get the file path for a specific font and variant.
        
        Args:
            font_name (str): Name of the font
            variant (str): Font variant (regular, bold, italic, etc.)
        
        Returns:
            str: Path to font file or None if not found
        """
        # Try exact match first
        font_key = f"{font_name}-{variant}"
        if font_key in self.installed_fonts:
            return self.installed_fonts[font_key]
        
        # Try case-insensitive match
        for key, path in self.installed_fonts.items():
            if key.lower() == font_key.lower():
                return path
        
        # Try partial match
        for key, path in self.installed_fonts.items():
            if font_name.replace(' ', '').lower() in key.lower():
                return path
        
        return None
    
    def list_installed_fonts(self, category: str = None) -> List[str]:
        """
        List all installed fonts, optionally filtered by category.
        
        Args:
            category (str): Font category to filter by
        
        Returns:
            List of font names
        """
        if category and category in self.font_categories:
            return self.font_categories[category]
        
        return list(self.installed_fonts.keys())
    
    def test_font(self, font_name: str, variant: str = 'regular') -> bool:
        """
        Test if a font can be loaded and used.
        
        Args:
            font_name (str): Name of the font to test
            variant (str): Font variant to test
        
        Returns:
            bool: True if font works, False otherwise
        """
        try:
            font_path = self.get_font_path(font_name, variant)
            if not font_path or not os.path.exists(font_path):
                return False
            
            # Try to load the font
            font = ImageFont.truetype(font_path, 24)
            
            # Test rendering
            img = Image.new('RGB', (100, 50), 'white')
            draw = ImageDraw.Draw(img)
            draw.text((10, 10), "Test", font=font, fill='black')
            
            return True
            
        except Exception as e:
            print(f"⚠️ Font test failed for {font_name}-{variant}: {e}")
            return False
    
    def create_font_preview(self, output_path: str, text: str = "The Quick Brown Fox") -> str:
        """
        Create a preview image showing all installed fonts.
        
        Args:
            output_path (str): Path for the preview image
            text (str): Text to display in each font
        
        Returns:
            str: Path to the created preview image
        """
        try:
            # Calculate image dimensions
            fonts_per_row = 3
            font_height = 60
            font_width = 400
            margin = 20
            
            installed_count = len(self.installed_fonts)
            rows = (installed_count + fonts_per_row - 1) // fonts_per_row
            
            img_width = fonts_per_row * font_width + (fonts_per_row + 1) * margin
            img_height = rows * font_height + (rows + 1) * margin
            
            # Create image
            img = Image.new('RGB', (img_width, img_height), 'white')
            draw = ImageDraw.Draw(img)
            
            # Draw fonts
            x, y = margin, margin
            for i, (font_key, font_path) in enumerate(self.installed_fonts.items()):
                try:
                    font = ImageFont.truetype(font_path, 24)
                    draw.text((x, y), f"{font_key}: {text}", font=font, fill='black')
                except:
                    # Fallback to default font
                    draw.text((x, y), f"{font_key}: {text}", fill='black')
                
                # Move to next position
                x += font_width
                if (i + 1) % fonts_per_row == 0:
                    x = margin
                    y += font_height
            
            # Save image
            img.save(output_path)
            print(f"✅ Font preview saved to: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ Failed to create font preview: {e}")
            return ""
    
    def get_font_info(self) -> Dict:
        """
        Get comprehensive information about the font system.
        
        Returns:
            Dict with font system information
        """
        return {
            'fonts_directory': str(self.fonts_dir),
            'total_fonts': len(self.installed_fonts),
            'categories': {cat: len(fonts) for cat, fonts in self.font_categories.items()},
            'recommended_available': {
                cat: len([f for f in fonts if any(f.replace(' ', '').lower() in key.lower() 
                         for key in self.installed_fonts.keys())])
                for cat, fonts in self.recommended_fonts.items()
            },
            'font_list': list(self.installed_fonts.keys())[:20]  # First 20 fonts
        }
    
    def cleanup_fonts(self):
        """Remove unused or corrupted font files."""
        removed_count = 0
        
        for font_key, font_path in list(self.installed_fonts.items()):
            if not os.path.exists(font_path):
                del self.installed_fonts[font_key]
                removed_count += 1
            elif not self.test_font(font_key.split('-')[0], font_key.split('-')[-1]):
                try:
                    os.remove(font_path)
                    del self.installed_fonts[font_key]
                    removed_count += 1
                except:
                    pass
        
        print(f"🧹 Cleaned up {removed_count} font files")
        return removed_count


# Convenience functions
def setup_video_fonts(categories: List[str] = None, fonts_dir: str = None) -> FontManager:
    """
    Quick setup function to install recommended fonts for video overlays.
    
    Args:
        categories (List[str]): Font categories to install
        fonts_dir (str): Directory to store fonts
    
    Returns:
        FontManager: Configured font manager instance
    """
    fm = FontManager(fonts_dir)
    results = fm.install_recommended_fonts(categories or ['display', 'sans_serif', 'serif'])
    
    print(f"\n✅ Font setup complete!")
    print(f"📊 Installation results:")
    for category, fonts in results.items():
        print(f"   {category}: {len(fonts)} fonts installed")
    
    return fm


def get_available_fonts(fonts_dir: str = None) -> List[str]:
    """
    Get list of all available fonts.
    
    Args:
        fonts_dir (str): Directory containing fonts
    
    Returns:
        List of available font names
    """
    fm = FontManager(fonts_dir)
    return fm.list_installed_fonts()


if __name__ == "__main__":
    """Example usage of the FontManager."""
    
    print("🔤 Font Manager Demo")
    print("=" * 40)
    
    # Setup fonts for video overlays
    font_manager = setup_video_fonts(['display', 'sans_serif', 'decorative'])
    
    # Show font information
    info = font_manager.get_font_info()
    print(f"\n📊 Font System Info:")
    print(f"   Directory: {info['fonts_directory']}")
    print(f"   Total fonts: {info['total_fonts']}")
    print(f"   Categories: {info['categories']}")
    
    # Create font preview
    preview_path = "outputs_test/font_preview.png"
    font_manager.create_font_preview(preview_path, "Video Text Overlay")
    
    # Test a few fonts
    print(f"\n🧪 Testing fonts:")
    test_fonts = ['Bebas Neue', 'Roboto', 'Oswald']
    for font in test_fonts:
        works = font_manager.test_font(font)
        status = "✅" if works else "❌"
        print(f"   {status} {font}")
    
    print(f"\n🎉 Font Manager ready for video text overlays!")