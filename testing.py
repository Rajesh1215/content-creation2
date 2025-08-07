import vid_lib
import os

TransitionProcessor = vid_lib.TransitionProcessor()
OverlayProcessor = vid_lib.OverlayProcessor()
SmartZoomProcessor = vid_lib.SmartZoomProcessor()
vid1_path="input_vids/vid1.mp4"
vid2_path="input_vids/vid5.mp4"
mask_path="/Users/rajeshkammaluri/mine/content_creation2/masks/12F888piCUPY.mp4"
overlay_path="/Users/rajeshkammaluri/mine/content_creation2/gap_cutter_output2/20 Transitions (Orange)_segment_01.mp4"

vid1 = TransitionProcessor.load_video(vid1_path)
target_size = (1080, 1920)
vid2 = TransitionProcessor.load_video(vid2_path)
vid2 = vid2.resize(target_size)
vid1 = vid1.resize(target_size)
mask = TransitionProcessor.load_video(mask_path)
mask = mask.resize(target_size)
overlay = TransitionProcessor.load_video(overlay_path)
overlay = overlay.resize(target_size)
config = {
    "transition_type": "mask",
    "duration": 0.7,
    "fade_type": "out_in",
    "mask_video": mask,
    "default_video": 1,
    "overlay_opacity": 0.8,
    "color_tolerance": 30,
    "color_assignments": {
        (0, 0, 0): 1,
        (255, 255, 255): 2,
    }
}


# TransitionProcessor.save_video(vid2, "outputs_test/vid2.mp4")
# TransitionProcessor.save_video(vid1, "outputs_test/vid1.mp4")
cross_fade_video,cross_fade_junction_info = TransitionProcessor.create_transition(
    video1=vid1,
    video2=vid2,
    transition_type="fade",
    transition_config=config,

)
output_path="outputs_test/mask_transition_video.mp4"
print(cross_fade_junction_info)

if not os.path.exists(output_path):
    TransitionProcessor.save_video(cross_fade_video, output_path)

# overlay_output_path="outputs_test/overlay_video.mp4"
# cross_fade_junction_info["video"]= overlay
# overlay_video = OverlayProcessor.apply_overlay(cross_fade_video, cross_fade_junction_info)

# if not os.path.exists(overlay_output_path):
#     TransitionProcessor.save_video(overlay_video, overlay_output_path)
# zoomtime = cross_fade_junction_info["start"] -0.3
# zoom_config = {
#     "zoom_sequence": [
#         {"time": zoomtime, "zoom": 1.5, "center": (0.5, 0.5), "type": "dynamic", "duration": 0.3, "speed": "smooth"},
#         {"time": zoomtime+0.3, "zoom": 1.3, "center": (0.5, 0.5), "type": "dynamic", "duration": 0.3, "speed": "smooth"},
#         {"time": zoomtime+0.6, "zoom": 1.5, "center": (0.5, 0.5), "type": "dynamic", "duration": 0.3, "speed": "smooth"},
#         {"time": zoomtime+0.9, "zoom": 1.0, "center": (0.5, 0.5), "type": "static", "duration": 0.2, "speed": "smooth"},
#     ]
# }

# apply_zoom_sequence_output_path = "outputs_test/apply_zoom_sequence_video.mp4"

# apply_zoom_sequence_video = SmartZoomProcessor.apply_zoom_sequence(overlay_video, zoom_config["zoom_sequence"])

# TransitionProcessor.save_video(apply_zoom_sequence_video, apply_zoom_sequence_output_path)

bbox_overlay_path="/Users/rajeshkammaluri/mine/content_creation2/input_vids/sliders/slider_multiple_sliders.mp4"

bbox_overlay = TransitionProcessor.load_video(bbox_overlay_path)
# Don't resize here - let spatial overlay handle proper resizing
print(f"🎯 Original slider video: duration={bbox_overlay.duration:.2f}s, size={bbox_overlay.size}")

print(f"🎯 Arrow video duration: {bbox_overlay.duration:.2f}s, size: {bbox_overlay.size}")
print(f"🎯 Base video duration: {vid1.duration:.2f}s, size: {vid1.size}")

# Test 2: With chroma key to remove black background
bbox_overlay_config5 = {
                'mode': 'spatial',
                'bbox': (0, 0, 1920, 1080),  # Larger and more centered
                'rotation': 0,   # No rotation first
                'scale': 1.0,    # Normal size
                'chroma_key': True,   # Enable chroma key
                'chroma_color': (0, 0, 0),  # Remove black
                'chroma_tolerance': 3,
                'chroma_softness': 3,
                'opacity': 1,  # Semi-transparent
                'video': bbox_overlay,
                'start': 1.0,    # Start at 1 second
                'duration': 4.0, # 2 second duration
            }
actual_overlay_video = OverlayProcessor.apply_overlay(vid1, bbox_overlay_config5)

bbox_overlay_output_path="outputs_test/bbox_overlay_video_debug.mp4"
# Force creation by removing if exists
if os.path.exists(bbox_overlay_output_path):
    os.remove(bbox_overlay_output_path)
print(f"📺 Saving spatial overlay to: {bbox_overlay_output_path}")
print(f"📏 Result clip duration: {actual_overlay_video.duration:.2f}s, size: {actual_overlay_video.size}")
TransitionProcessor.save_video(actual_overlay_video, bbox_overlay_output_path)

print("done")