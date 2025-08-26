# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview
This is a Python video content creation library that provides comprehensive video processing capabilities including text overlays, transitions, zoom effects, and various animation features. The codebase uses MoviePy as its core video processing framework along with PIL/Pillow for image manipulation.

## Key Dependencies
- MoviePy for video processing
- PIL/Pillow for image manipulation  
- NumPy for numerical operations
- OpenCV (cv2) for advanced image processing
- Standard font management through system fonts and custom fonts in `/fonts` directory

## Architecture

### Core Module Structure
The main library is located in `vid_lib/` with the following components:

- **text_generator.py**: Comprehensive text overlay system with animations, styling, backgrounds, and effects. Supports fonts, colors, positioning, shadows, glows, and various animation types (fade, slide, zoom, typewriter, highlighting).

- **transitions.py**: Video transition processor handling fades, slides, zooms, mask-based transitions, and automatic junction point detection. Version 2.0.0 with modular effect integration.

- **overlays.py**: Fixed overlay processor using concatenation approach to handle overlays without black screen issues. Manages timing and compositing.

- **zoom.py**: Stateful zoom system tracking zoom levels (1.0 = standard) with smooth transitions, easing functions, and sequence support.

- **font_manager.py**: Font discovery, downloading from Google Fonts, system installation, and validation. Manages font categories and variations.

- **arrows.py**: Arrow trajectory animation system with Bezier curves, various arrow styles, and glow effects for creating animated arrow overlays.

- **sliders.py**: Optimized slider animation engine supporting linear/circular sliders with various easing functions and visual effects.

- **standards.py**: Configuration definitions for standard video intro/outro patterns, backgrounds, and preset zoom configurations.

### File Organization
- `/fonts/`: Custom font storage (zipped font files)
- `/input_vids/`: Source video files organized by type (arrows, sliders, etc.)
- `/masks/`: Mask video files for transitions
- `/outputs/` and `/outputs_test/`: Generated video outputs
- `/gap_cutter_output2/`: Processed video segments
- `/temp/`: Temporary working directory

## Common Development Tasks

### Running Video Processing
```python
from vid_lib import TextGenerator, TransitionProcessor, OverlayProcessor, SmartZoomProcessor

# Example usage pattern for text overlay
text_gen = TextGenerator()
result = text_gen.add_text_to_video(
    video_path="input_vids/vid1.mp4",
    output_path="outputs/result.mp4",
    text_config={...}
)
```

### Testing Font Installation
The system includes manual font installation capabilities through the FontManager class. Fonts can be downloaded from Google Fonts or loaded from the local `/fonts` directory.

### Working with Transitions
Transitions support automatic junction detection and can be chained with overlays and effects. The TransitionProcessor handles all major transition types with configurable timing.

## Important Notes
- All video processing uses MoviePy's VideoFileClip as the base
- Coordinate systems use normalized values (0.0-1.0) for positioning
- The zoom system maintains state across operations (1.0 = standard reference)
- Font management integrates with both system fonts and custom downloaded fonts
- Effects can be stacked and combined through the modular architecture