import vid_lib

TransitionProcessor = vid_lib.TransitionProcessor()

vid1_path="vid1.mp4"
vid2_path="vid5.mp4"
mask_path="/Users/rajeshkammaluri/mine/content_creation2/masks/12F888piCUPY.mp4"


vid1 = TransitionProcessor.load_video(vid1_path)
target_size = (1080, 1920)
vid2 = TransitionProcessor.load_video(vid2_path)
vid2 = vid2.resize(target_size)
vid1 = vid1.resize(target_size)
mask = TransitionProcessor.load_video(mask_path)
mask = mask.resize(target_size)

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


TransitionProcessor.save_video(cross_fade_video, output_path)