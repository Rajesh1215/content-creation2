#!/usr/bin/env python3
"""
Test script for the new Spatial Overlay functionality
===================================================

This script demonstrates the advanced spatial overlay features:
- BBox positioning and sizing
- Rotation (including multiple rotations)
- Chroma key removal (default: black)
- Static vs Dynamic transformations
- Smooth easing animations
"""

import vid_lib
import os

def test_spatial_overlay():
    """Test the spatial overlay functionality."""
    
    # Initialize processors
    TransitionProcessor = vid_lib.TransitionProcessor()
    OverlayProcessor = vid_lib.OverlayProcessor()
    
    # Load videos
    vid1_path = "input_vids/vid1.mp4"
    overlay_path = "/Users/rajeshkammaluri/mine/content_creation2/gap_cutter_output2/20 Transitions (Orange)_segment_01.mp4"
    
    if not os.path.exists(vid1_path):
        print(f"❌ Base video not found: {vid1_path}")
        return
    
    if not os.path.exists(overlay_path):
        print(f"❌ Overlay video not found: {overlay_path}")
        return
    
    # Load and prepare videos
    print("🎬 Loading videos...")
    base_clip = TransitionProcessor.load_video(vid1_path)
    overlay_clip = TransitionProcessor.load_video(overlay_path)
    
    target_size = (1080, 1920)  # Vertical video format
    base_clip = base_clip.resize(target_size)
    overlay_clip = overlay_clip.resize((400, 300))  # Smaller overlay
    
    print(f"✅ Base clip: {base_clip.duration:.1f}s, Size: {base_clip.size}")
    print(f"✅ Overlay clip: {overlay_clip.duration:.1f}s, Size: {overlay_clip.size}")
    
    # Test 1: Static Spatial Overlay with Chroma Key
    print("\n🧪 Test 1: Static Spatial Overlay with Chroma Key")
    static_config = {
        'mode': 'spatial',
        'video': overlay_clip,
        'start': 1.0,
        'duration': 3.0,
        
        # Spatial properties
        'bbox': (100, 200, 400, 300),  # x, y, width, height
        'rotation': 45,  # 45 degree rotation
        'scale': 1.2,
        
        # Chroma key to remove black
        'chroma_key': True,
        'chroma_color': (0, 0, 0),  # Remove black
        'chroma_tolerance': 30,
        'chroma_softness': 3,
        
        # Appearance
        'opacity': 0.8,
        'fade_in': 0.3,
        'fade_out': 0.3
    }
    
    static_result = OverlayProcessor.apply_overlay(base_clip, static_config)
    static_output = "outputs_test/spatial_static_overlay.mp4"
    
    if not os.path.exists(static_output):
        print(f"💾 Saving static spatial overlay: {static_output}")
        TransitionProcessor.save_video(static_result, static_output)
        print("✅ Static spatial overlay saved!")
    else:
        print(f"⏭️ Static output already exists: {static_output}")
    
    # Test 2: Dynamic Spatial Overlay with Animation
    print("\n🧪 Test 2: Dynamic Spatial Overlay with Animation")
    dynamic_config = {
        'mode': 'spatial',
        'video': overlay_clip,
        'start': 5.0,
        'duration': 4.0,
        
        # Starting spatial properties
        'bbox': (50, 100, 300, 200),
        'rotation': 0,
        'scale': 0.8,
        
        # Ending spatial properties (dynamic animation)
        'end_bbox': (600, 800, 400, 300),
        'end_rotation': 720,  # Two full rotations!
        'end_scale': 1.5,
        
        # Chroma key
        'chroma_key': True,
        'chroma_color': (0, 0, 0),
        'chroma_tolerance': 35,
        'chroma_softness': 4,
        
        # Animation
        'easing': 'ease_in_out',
        'opacity': 0.9,
        'fade_in': 0.5,
        'fade_out': 0.5
    }
    
    dynamic_result = OverlayProcessor.apply_overlay(static_result, dynamic_config)
    dynamic_output = "outputs_test/spatial_dynamic_overlay.mp4"
    
    if not os.path.exists(dynamic_output):
        print(f"💾 Saving dynamic spatial overlay: {dynamic_output}")
        TransitionProcessor.save_video(dynamic_result, dynamic_output)
        print("✅ Dynamic spatial overlay saved!")
    else:
        print(f"⏭️ Dynamic output already exists: {dynamic_output}")
    
    # Test 3: Using Preset Configurations
    print("\n🧪 Test 3: Using Preset Configurations")
    presets = OverlayProcessor.get_overlay_presets()
    
    # Show available spatial presets
    spatial_presets = {k: v for k, v in presets.items() if k.startswith('spatial')}
    print("📋 Available spatial presets:")
    for preset_name in spatial_presets.keys():
        print(f"   • {preset_name}")
    
    # Use a preset
    preset_config = presets['spatial_rotating'].copy()
    preset_config['video'] = overlay_clip
    preset_config['start'] = 10.0
    preset_config['duration'] = 3.0
    
    preset_result = OverlayProcessor.apply_overlay(dynamic_result, preset_config)
    preset_output = "outputs_test/spatial_preset_overlay.mp4"
    
    if not os.path.exists(preset_output):
        print(f"💾 Saving preset spatial overlay: {preset_output}")
        TransitionProcessor.save_video(preset_result, preset_output)
        print("✅ Preset spatial overlay saved!")
    else:
        print(f"⏭️ Preset output already exists: {preset_output}")
    
    print("\n🎉 All spatial overlay tests completed!")
    print("\n📁 Output files:")
    print(f"   • {static_output}")
    print(f"   • {dynamic_output}")
    print(f"   • {preset_output}")
    
    return preset_result

def demonstrate_features():
    """Demonstrate key features with examples."""
    print("\n" + "="*60)
    print("🚀 SPATIAL OVERLAY FEATURES DEMONSTRATION")
    print("="*60)
    
    print("""
📦 Key Features Implemented:

1. 📍 BBOX POSITIONING
   - Precise (x, y, width, height) placement
   - Dynamic movement between positions
   
2. 🔄 ROTATION
   - 0-360° rotation (and beyond!)
   - 720° = two full rotations
   - Smooth rotation animations
   
3. 📏 SCALING
   - Uniform scaling: scale = 1.5
   - Independent scaling: scale = (1.2, 0.8)
   - Dynamic scale transitions
   
4. 🎭 CHROMA KEY
   - Remove any color (default: black)
   - Configurable tolerance and softness
   - Perfect for green screen or black removal
   
5. ⚡ STATIC vs DYNAMIC
   - Static: Fixed properties throughout
   - Dynamic: Smooth transitions between start/end
   
6. 🎨 EASING OPTIONS
   - linear, ease_in, ease_out, ease_in_out, bounce
   
7. 🎭 FADE EFFECTS
   - Configurable fade in/out
   - Opacity control
""")

if __name__ == "__main__":
    print("🎬 Testing Spatial Overlay System...")
    demonstrate_features()
    test_spatial_overlay()