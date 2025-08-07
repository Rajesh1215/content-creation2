#!/usr/bin/env python3
"""
Simple Subtitle Generator - Command Line Interface
"""

import os
import sys
from subtitle_generator import SubtitleGenerator

def main():
    """Generate subtitle video with audio and optional word highlighting"""
    
    print("🎬 Subtitle Generator")
    print("=" * 40)
    
    # Parse arguments
    if len(sys.argv) < 3:
        print("❌ Usage:")
        print(f"  python {sys.argv[0]} <captions.json> <source_video.mp4> [output.mp4] [highlight=true/false] [overlay=true/false]")
        print(f"")
        print(f"Examples:")
        print(f"  python {sys.argv[0]} captions.json video.mp4")
        print(f"  python {sys.argv[0]} captions.json video.mp4 my_subtitles.mp4")
        print(f"  python {sys.argv[0]} captions.json video.mp4 highlighted.mp4 true")
        print(f"  python {sys.argv[0]} captions.json video.mp4 overlay.mp4 true true  # Highlight + Overlay on video")
        print(f"  python {sys.argv[0]} captions.json video.mp4 black_bg.mp4 false false  # Black background")
        return
    
    captions_json = sys.argv[1]
    source_video_path = sys.argv[2]
    output_path = sys.argv[3] if len(sys.argv) > 3 else "subtitles_output.mp4"
    highlight_words = sys.argv[4].lower() == 'true' if len(sys.argv) > 4 else False
    overlay_on_video = sys.argv[5].lower() == 'true' if len(sys.argv) > 5 else True  # Default to overlay
    
    # Check if files exist
    if not os.path.exists(captions_json):
        print(f"❌ Error: Captions file not found: {captions_json}")
        return
    
    if not os.path.exists(source_video_path):
        print(f"❌ Error: Source video not found: {source_video_path}")
        return
    
    print(f"📄 Captions: {captions_json}")
    print(f"🎬 Source video: {source_video_path}")
    print(f"🎯 Output: {output_path}")
    print(f"🎨 Word highlighting: {'✅ Enabled' if highlight_words else '❌ Disabled'}")
    print(f"📺 Video overlay: {'✅ On original video' if overlay_on_video else '❌ Black background'}")
    
    # Create generator
    generator = SubtitleGenerator(
        video_width=1280,
        video_height=720,
        fps=30
    )
    
    # Configure style based on highlighting option
    if highlight_words:
        style = {
            'font_size': 46,
            'text_color': (255, 255, 255, 255),        # White text
            'border_width': 2,
            'padding': 20,
            'fade_in_duration': 0.1,
            'fade_out_duration': 0.1,
            'highlight_words': True,
            'highlight_color': (255, 165, 0, 255),     # Orange
            'highlight_scale': 1.3,                    # 30% bigger
        }
        print("🎨 Using word-by-word highlighting mode")
    else:
        style = {
            'font_size': 46,
            'text_color': (255, 255, 255, 255),        # White text
            'border_width': 2,
            'padding': 20,
            'fade_in_duration': 0.2,
            'fade_out_duration': 0.2,
            'highlight_words': False
        }
        print("📝 Using regular caption mode")
    
    try:
        # Generate subtitle video
        result_path = generator.generate_subtitle_video(
            captions_json=captions_json,
            source_video_path=source_video_path,
            output_path=output_path,
            style=style,
            overlay_on_video=overlay_on_video
        )
        
        print(f"\n🎉 SUCCESS!")
        print(f"📁 Subtitle video created: {result_path}")
        if overlay_on_video:
            print(f"🎯 Video: Subtitles overlaid on original video")
        else:
            print(f"🎯 Video: Subtitles on black background")
        print(f"🎵 Audio: From original source video")
        if highlight_words:
            print(f"🎨 Feature: Words highlighted in orange as spoken")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()