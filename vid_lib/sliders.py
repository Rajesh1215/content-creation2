import numpy as np
import cv2
from moviepy.editor import VideoClip
import math
from typing import Dict, Any, List, Tuple

class SliderAnimator:
    """Optimized slider animation engine"""
    
    def __init__(self, size=(512, 512)):
        self.width, self.height = size
    
    def ease(self, t: float, type: str = 'linear') -> float:
        """Apply easing function"""
        t = max(0, min(1, t))
        return {
            'linear': t,
            'ease_in': t * t,
            'ease_out': 1 - (1 - t) * (1 - t),
            'ease_in_out': 2 * t * t if t < 0.5 else 1 - 2 * (1 - t) * (1 - t),
            'bounce': 2 * t if t < 0.5 else 2 * (1 - t)
        }.get(type, t)
    
    def draw_effects(self, img: np.ndarray, center: Tuple[int, int], color: Tuple[int, int, int], 
                    shadow: bool = False, glow: bool = False, size: int = 5) -> None:
        """Draw shadow and glow effects"""
        if shadow:
            shadow_pos = (center[0] + 3, center[1] + 3)
            cv2.circle(img, shadow_pos, size, (20, 20, 20), -1)
        
        if glow:
            glow_img = np.zeros_like(img, dtype=np.float32)
            cv2.circle(glow_img, center, size + 3, color, -1)
            glow_img = cv2.GaussianBlur(glow_img, (11, 11), 0) * 0.3
            img[:] = cv2.add(img, np.clip(glow_img, 0, 255).astype(np.uint8))
    
    def draw_linear_slider(self, img: np.ndarray, config: Dict[str, Any], progress: float) -> None:
        """Draw linear slider"""
        start = config.get('start', (50, 256))
        end = config.get('end', (462, 256))
        width = config.get('width', 20)
        bg_color = config.get('bg_color', (80, 80, 80))
        active_color = config.get('active_color', (0, 255, 0))
        button_size = config.get('button_size', 15)
        
        # Draw track
        cv2.line(img, start, end, bg_color, width)
        
        # Draw active portion
        if progress > 0:
            current_x = int(start[0] + (end[0] - start[0]) * progress)
            current_y = int(start[1] + (end[1] - start[1]) * progress)
            cv2.line(img, start, (current_x, current_y), active_color, width)
            
            # Draw button
            self.draw_effects(img, (current_x, current_y), active_color, 
                            config.get('shadow', False), config.get('glow', False), button_size)
            cv2.circle(img, (current_x, current_y), button_size, (255, 255, 255), -1)
            cv2.circle(img, (current_x, current_y), button_size, (200, 200, 200), 2)
    
    def draw_circular_slider(self, img: np.ndarray, config: Dict[str, Any], progress: float) -> None:
        """Draw circular slider"""
        center = config.get('center', (256, 256))
        radius = config.get('radius', 100)
        width = config.get('width', 20)
        start_angle = math.radians(config.get('start_angle', -90))
        end_angle = math.radians(config.get('end_angle', 270))
        bg_color = config.get('bg_color', (80, 80, 80))
        active_color = config.get('active_color', (0, 255, 0))
        button_size = config.get('button_size', 12)
        
        # Draw background arc
        cv2.ellipse(img, center, (radius, radius), 0, 
                   math.degrees(start_angle), math.degrees(end_angle), bg_color, width)
        
        # Draw active arc
        if progress > 0:
            current_angle = start_angle + (end_angle - start_angle) * progress
            cv2.ellipse(img, center, (radius, radius), 0, 
                       math.degrees(start_angle), math.degrees(current_angle), active_color, width)
            
            # Draw button
            button_x = int(center[0] + radius * math.cos(current_angle))
            button_y = int(center[1] + radius * math.sin(current_angle))
            
            self.draw_effects(img, (button_x, button_y), active_color,
                            config.get('shadow', False), config.get('glow', False), button_size)
            cv2.circle(img, (button_x, button_y), button_size, (255, 255, 255), -1)
            cv2.circle(img, (button_x, button_y), button_size, (200, 200, 200), 2)
    
    def create_frame(self, configs: List[Dict[str, Any]], t: float) -> np.ndarray:
        """Create animation frame"""
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
        for config in configs:
            start_time = config.get('start_time', 0)
            duration = config.get('duration', 3.0)
            
            if start_time <= t <= start_time + duration:
                local_t = (t - start_time) / duration
                
                if config.get('static', False):
                    progress = config.get('progress', 0.7)
                else:
                    progress = self.ease(local_t, config.get('easing', 'linear'))
                
                slider_type = config.get('type', 'linear')
                if slider_type == 'linear':
                    self.draw_linear_slider(frame, config, progress)
                elif slider_type == 'circular':
                    self.draw_circular_slider(frame, config, progress)
        
        return frame
    
    def animate(self, configs: List[Dict[str, Any]], duration: float = 5.0, fps: int = 30) -> VideoClip:
        """Create slider animation"""
        def make_frame(t):
            return self.create_frame(configs, t)
        
        return VideoClip(make_frame, duration=duration)

# Example configurations
def get_examples():
    return {
        'basic_linear': [{
            'type': 'linear',
            'start': (50, 256),
            'end': (462, 256),
            'active_color': (0, 255, 0),
            'duration': 3.0
        }],
        
        'colorful_linear': [{
            'type': 'linear',
            'start': (80, 200),
            'end': (432, 200),
            'width': 25,
            'bg_color': (60, 60, 120),
            'active_color': (255, 100, 255),
            'button_size': 18,
            'shadow': True,
            'glow': True,
            'easing': 'ease_in_out',
            'duration': 4.0
        }],
        
        'circular_basic': [{
            'type': 'circular',
            'center': (256, 256),
            'radius': 100,
            'active_color': (255, 165, 0),
            'duration': 4.0
        }],
        
        'multiple_sliders': [
            {
                'type': 'linear',
                'start': (50, 150),
                'end': (462, 150),
                'active_color': (255, 0, 0),
                'easing': 'ease_in',
                'start_time': 0,
                'duration': 3.0
            },
            {
                'type': 'linear',
                'start': (50, 250),
                'end': (462, 250),
                'active_color': (0, 255, 0),
                'easing': 'linear',
                'start_time': 0.5,
                'duration': 3.0
            },
            {
                'type': 'circular',
                'center': (400, 350),
                'radius': 50,
                'active_color': (255, 255, 0),
                'easing': 'ease_in_out',
                'start_time': 1.5,
                'duration': 2.5
            }
        ],
        
        'static_slider': [{
            'type': 'linear',
            'start': (100, 300),
            'end': (412, 300),
            'active_color': (255, 165, 0),
            'shadow': True,
            'glow': True,
            'static': True,
            'progress': 0.7,
            'duration': 3.0
        }]
    }

# Test and run functions
def create_videos():
    """Create all slider animations"""
    print("🎚️ Creating Slider Animations")
    print("=" * 40)
    
    animator = SliderAnimator()
    examples = get_examples()
    
    for name, config in examples.items():
        print(f"Creating {name}...")
        duration = max(cfg.get('start_time', 0) + cfg.get('duration', 3.0) for cfg in config)
        clip = animator.animate(config, duration=duration)
        clip.write_videofile(f"slider_{name}.mp4", fps=30, verbose=False, logger=None)
        clip.close()
    
    print("✅ All animations created!")

def test_functionality():
    """Quick test"""
    print("🧪 Testing...")
    animator = SliderAnimator()
    frame = animator.create_frame(get_examples()['basic_linear'], 1.5)
    assert frame.shape == (512, 512, 3)
    print("✅ Test passed!")

if __name__ == "__main__":
    import sys
    
    # if len(sys.argv) > 1 and sys.argv[1] == "create":
    create_videos()
    # else:
        # test_functionality()
        # print("\nUsage:")
        # print("  python script.py test   - Run test")
        # print("  python script.py create - Create all videos")