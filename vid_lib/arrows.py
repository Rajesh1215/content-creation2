import numpy as np
import cv2
from moviepy.editor import VideoClip
import json
import math
from typing import List, Tuple, Dict, Any

class ArrowTrajectoryAnimator:
    def __init__(self, size=(512, 512)):
        """
        Initialize the arrow trajectory animator
        
        Parameters:
        size (tuple): Canvas size (width, height)
        """
        self.width, self.height = size
        self.background_color = (0, 0, 0)  # Black background
        
    def interpolate_point(self, p1: Tuple[float, float], p2: Tuple[float, float], t: float) -> Tuple[float, float]:
        """Linear interpolation between two points"""
        x = p1[0] + (p2[0] - p1[0]) * t
        y = p1[1] + (p2[1] - p1[1]) * t
        return (x, y)
    
    def bezier_curve(self, points: List[Tuple[float, float]], t: float) -> Tuple[float, float]:
        """Calculate point on Bezier curve at parameter t (0-1)"""
        n = len(points) - 1
        if n == 0:
            return points[0]
        
        # De Casteljau's algorithm
        working_points = points.copy()
        for i in range(n):
            new_points = []
            for j in range(len(working_points) - 1):
                new_point = self.interpolate_point(working_points[j], working_points[j + 1], t)
                new_points.append(new_point)
            working_points = new_points
        
        return working_points[0]
    
    def calculate_trajectory_points(self, trajectory_config: Dict[str, Any], num_points: int = 100) -> List[Tuple[float, float]]:
        """Calculate all points along the trajectory"""
        path_type = trajectory_config.get('path_type', 'straight')
        points = trajectory_config['points']
        
        trajectory_points = []
        
        if path_type == 'straight':
            # Simple linear path
            start, end = points[0], points[1]
            for i in range(num_points):
                t = i / (num_points - 1)
                point = self.interpolate_point(start, end, t)
                trajectory_points.append(point)
                
        elif path_type == 'curved':
            # Bezier curve path
            for i in range(num_points):
                t = i / (num_points - 1)
                point = self.bezier_curve(points, t)
                trajectory_points.append(point)
                
        elif path_type == 'arc':
            # Circular arc path
            start, end = points[0], points[1]
            center = trajectory_config.get('center', ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2))
            
            # Calculate angles
            start_angle = math.atan2(start[1] - center[1], start[0] - center[0])
            end_angle = math.atan2(end[1] - center[1], end[0] - center[0])
            
            # Handle angle wrapping
            if trajectory_config.get('clockwise', False):
                if end_angle > start_angle:
                    end_angle -= 2 * math.pi
            else:
                if end_angle < start_angle:
                    end_angle += 2 * math.pi
            
            radius = math.sqrt((start[0] - center[0])**2 + (start[1] - center[1])**2)
            
            for i in range(num_points):
                t = i / (num_points - 1)
                angle = start_angle + (end_angle - start_angle) * t
                x = center[0] + radius * math.cos(angle)
                y = center[1] + radius * math.sin(angle)
                trajectory_points.append((x, y))
        
        return trajectory_points
    
    def draw_arrowhead(self, img: np.ndarray, tip: Tuple[int, int], direction: Tuple[float, float], 
                      color: Tuple[int, int, int], size: int = 12, shadow_offset: int = 0, shadow_color: Tuple[int, int, int] = None):
        """Draw arrowhead at the tip with optional shadow"""
        # Normalize direction vector
        length = math.sqrt(direction[0]**2 + direction[1]**2)
        if length == 0:
            return
        
        dir_x, dir_y = direction[0] / length, direction[1] / length
        
        # Calculate arrowhead points
        arrow_length = size
        arrow_angle = math.pi / 6  # 30 degrees
        
        # Perpendicular vector
        perp_x, perp_y = -dir_y, dir_x
        
        # Arrow wing points
        wing1_x = tip[0] - arrow_length * dir_x + arrow_length * 0.5 * perp_x
        wing1_y = tip[1] - arrow_length * dir_y + arrow_length * 0.5 * perp_y
        wing2_x = tip[0] - arrow_length * dir_x - arrow_length * 0.5 * perp_x
        wing2_y = tip[1] - arrow_length * dir_y - arrow_length * 0.5 * perp_y
        
        # Draw shadow first if enabled
        if shadow_offset > 0 and shadow_color:
            shadow_tip = (tip[0] + shadow_offset, tip[1] + shadow_offset)
            shadow_wing1 = (int(wing1_x + shadow_offset), int(wing1_y + shadow_offset))
            shadow_wing2 = (int(wing2_x + shadow_offset), int(wing2_y + shadow_offset))
            
            shadow_points = np.array([shadow_tip, shadow_wing1, shadow_wing2], np.int32)
            cv2.fillPoly(img, [shadow_points], shadow_color)
        
        # Draw main arrowhead
        points = np.array([[tip[0], tip[1]], [int(wing1_x), int(wing1_y)], [int(wing2_x), int(wing2_y)]], np.int32)
        cv2.fillPoly(img, [points], color)
    
    def draw_glow_effect(self, img: np.ndarray, points: List[Tuple[int, int]], color: Tuple[int, int, int], 
                        glow_radius: int = 5, glow_intensity: float = 0.3):
        """Draw glow effect around a set of points"""
        if glow_radius <= 0:
            return
        
        # Create a temporary image for the glow effect
        glow_img = np.zeros_like(img, dtype=np.float32)
        
        # Draw the base shape on the glow image
        for point in points:
            if 0 <= point[0] < self.width and 0 <= point[1] < self.height:
                cv2.circle(glow_img, point, 1, color, -1)
        
        # Apply Gaussian blur for glow effect
        glow_img = cv2.GaussianBlur(glow_img, (glow_radius * 2 + 1, glow_radius * 2 + 1), 0)
        
        # Apply intensity and blend with original image
        glow_img = glow_img * glow_intensity
        
        # Convert back to uint8 and blend
        glow_img = np.clip(glow_img, 0, 255).astype(np.uint8)
        
        # Additive blending
        img[:] = cv2.add(img, glow_img)
    
    def draw_dotted_line(self, img: np.ndarray, start: Tuple[int, int], end: Tuple[int, int], 
                        color: Tuple[int, int, int], dot_size: int = 2, gap_size: int = 4, 
                        shadow_offset: int = 0, shadow_color: Tuple[int, int, int] = None,
                        glow_enabled: bool = False, glow_radius: int = 3, glow_intensity: float = 0.3) -> List[Tuple[int, int]]:
        """Draw dotted line between two points with optional shadow and glow, returns dot positions"""
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        dot_positions = []
        
        if distance == 0:
            return dot_positions
        
        # Normalize direction
        step_x = dx / distance
        step_y = dy / distance
        
        # Draw dots
        current_distance = 0
        dot_pattern_size = dot_size + gap_size
        
        while current_distance < distance:
            # Calculate current position
            x = int(start[0] + step_x * current_distance)
            y = int(start[1] + step_y * current_distance)
            
            # Draw dot if within dot portion of pattern
            if int(current_distance) % dot_pattern_size < dot_size:
                if 0 <= x < self.width and 0 <= y < self.height:
                    dot_positions.append((x, y))
                    
                    # Draw shadow first if enabled
                    if shadow_offset > 0 and shadow_color:
                        shadow_x = x + shadow_offset
                        shadow_y = y + shadow_offset
                        if 0 <= shadow_x < self.width and 0 <= shadow_y < self.height:
                            if dot_size <= 2:
                                cv2.circle(img, (shadow_x, shadow_y), max(1, dot_size // 2), shadow_color, -1)
                            else:
                                cv2.circle(img, (shadow_x, shadow_y), dot_size // 2, shadow_color, -1)
                    
                    # Draw main dot
                    if dot_size <= 2:
                        cv2.circle(img, (x, y), max(1, dot_size // 2), color, -1)
                    else:
                        cv2.circle(img, (x, y), dot_size // 2, color, -1)
            
            current_distance += 1
        
        return dot_positions
    
    def create_arrow_frame(self, trajectory_points: List[Tuple[float, float]], 
                          progress: float, config: Dict[str, Any]) -> np.ndarray:
        """Create a single frame of the arrow animation"""
        # Create black background
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
        # Get drawing parameters
        color = config.get('color', (255, 255, 255))  # Default white
        line_type = config.get('line_type', 'solid')  # solid, dotted
        line_width = config.get('line_width', 2)
        dot_size = config.get('dot_size', 2)
        gap_size = config.get('gap_size', 4)
        arrowhead_size = config.get('arrowhead_size', 12)
        
        # Shadow parameters
        shadow_enabled = config.get('shadow_enabled', False)
        shadow_offset = config.get('shadow_offset', 3)
        shadow_color = config.get('shadow_color', (50, 50, 50))  # Dark gray default
        
        # Glow parameters
        glow_enabled = config.get('glow_enabled', False)
        glow_radius = config.get('glow_radius', 5)
        glow_intensity = config.get('glow_intensity', 0.3)
        
        # Check if this is a static display (progress-independent)
        static_display = config.get('static_display', False)
        
        # Calculate how much of the path to draw
        total_points = len(trajectory_points)
        if static_display:
            # Show entire arrow regardless of progress
            points_to_draw = total_points
        else:
            # Progressive drawing based on progress
            points_to_draw = int(total_points * progress)
        
        if points_to_draw < 2:
            return frame
        
        # Collect all drawn points for glow effect
        all_drawn_points = []
        
        # Draw the trajectory line
        for i in range(points_to_draw - 1):
            start_point = (int(trajectory_points[i][0]), int(trajectory_points[i][1]))
            end_point = (int(trajectory_points[i + 1][0]), int(trajectory_points[i + 1][1]))
            
            # Ensure points are within bounds
            if (0 <= start_point[0] < self.width and 0 <= start_point[1] < self.height and
                0 <= end_point[0] < self.width and 0 <= end_point[1] < self.height):
                
                if line_type == 'solid':
                    # Draw shadow first if enabled
                    if shadow_enabled:
                        shadow_start = (start_point[0] + shadow_offset, start_point[1] + shadow_offset)
                        shadow_end = (end_point[0] + shadow_offset, end_point[1] + shadow_offset)
                        cv2.line(frame, shadow_start, shadow_end, shadow_color, line_width)
                    
                    # Draw main line
                    cv2.line(frame, start_point, end_point, color, line_width)
                    
                    # Collect points for glow effect
                    if glow_enabled:
                        # Sample points along the line for glow
                        dx = end_point[0] - start_point[0]
                        dy = end_point[1] - start_point[1]
                        distance = math.sqrt(dx**2 + dy**2)
                        if distance > 0:
                            samples = max(2, int(distance / 2))  # Sample every 2 pixels
                            for j in range(samples):
                                t = j / (samples - 1) if samples > 1 else 0
                                px = int(start_point[0] + dx * t)
                                py = int(start_point[1] + dy * t)
                                all_drawn_points.append((px, py))
                    
                elif line_type == 'dotted':
                    dot_positions = self.draw_dotted_line(frame, start_point, end_point, color, dot_size, gap_size,
                                        shadow_offset if shadow_enabled else 0,
                                        shadow_color if shadow_enabled else None,
                                        glow_enabled, glow_radius, glow_intensity)
                    
                    # Add dot positions for glow effect
                    if glow_enabled:
                        all_drawn_points.extend(dot_positions)
        
        # Draw arrowhead at the current end point
        if points_to_draw >= 2:
            current_tip = (int(trajectory_points[points_to_draw - 1][0]), 
                          int(trajectory_points[points_to_draw - 1][1]))
            
            # Calculate direction for arrowhead
            if points_to_draw >= 2:
                prev_point = trajectory_points[points_to_draw - 2]
                current_point = trajectory_points[points_to_draw - 1]
                direction = (current_point[0] - prev_point[0], current_point[1] - prev_point[1])
                
                if 0 <= current_tip[0] < self.width and 0 <= current_tip[1] < self.height:
                    self.draw_arrowhead(frame, current_tip, direction, color, arrowhead_size,
                                      shadow_offset if shadow_enabled else 0,
                                      shadow_color if shadow_enabled else None)
                    
                    # Add arrowhead points for glow
                    if glow_enabled:
                        all_drawn_points.append(current_tip)
        
        # Apply glow effect if enabled
        if glow_enabled and all_drawn_points:
            self.draw_glow_effect(frame, all_drawn_points, color, glow_radius, glow_intensity)
        
        return frame
    
    def animate_arrow(self, trajectory_config: Dict[str, Any], duration: float = 2.0, fps: int = 30) -> VideoClip:
        """Create animated arrow trajectory video"""
        # Check if trajectory has any animation points
        keyframes = trajectory_config.get('keyframes', [])
        points = trajectory_config.get('points', [])
        
        # If no trajectory points, show static arrow for the duration
        if not points or len(points) < 2:
            print(f"Warning: No valid trajectory points found. Creating static display.")
            # Create a simple static arrow for demonstration
            trajectory_config['points'] = [(100, 256), (412, 256)]  # Default horizontal arrow
            trajectory_config['static_display'] = True
        
        # Calculate trajectory points
        trajectory_points = self.calculate_trajectory_points(trajectory_config)
        
        def make_frame(t):
            # Calculate progress (0 to 1)
            if trajectory_config.get('static_display', False):
                # For static display, always show full arrow
                progress = 1.0
            else:
                # Normal progressive animation
                progress = min(t / duration, 1.0)
            
            # Create frame
            frame = self.create_arrow_frame(trajectory_points, progress, trajectory_config)
            
            return frame
        
        # Create video clip
        clip = VideoClip(make_frame, duration=duration)
        return clip
    
    def create_multiple_arrows(self, arrows_config: List[Dict[str, Any]], 
                             total_duration: float = 5.0, fps: int = 30) -> VideoClip:
        """Create animation with multiple arrows with different timings"""
        def make_frame(t):
            # Create black background
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            
            # Draw each arrow based on its timing
            for arrow_config in arrows_config:
                start_time = arrow_config.get('start_time', 0)
                arrow_duration = arrow_config.get('duration', 2.0)
                
                # Check if this arrow should be visible
                if start_time <= t <= start_time + arrow_duration:
                    # Calculate progress for this arrow
                    local_time = t - start_time
                    progress = min(local_time / arrow_duration, 1.0)
                    
                    # Calculate trajectory points
                    trajectory_points = self.calculate_trajectory_points(arrow_config)
                    
                    # Create arrow frame
                    arrow_frame = self.create_arrow_frame(trajectory_points, progress, arrow_config)
                    
                    # Composite onto main frame (simple additive blending)
                    mask = np.any(arrow_frame > 0, axis=2)
                    frame[mask] = arrow_frame[mask]
            
            return frame
        
        # Create video clip
        clip = VideoClip(make_frame, duration=total_duration)
        return clip


def create_example_config():
    """Create example arrow configurations"""
    examples = {
        "single_straight_arrow": {
            "path_type": "straight",
            "points": [(50, 256), (462, 256)],
            "color": (0, 255, 0),  # Green
            "line_type": "solid",
            "line_width": 4,
            "arrowhead_size": 15,
            "shadow_enabled": True,
            "shadow_offset": 4,
            "shadow_color": (0, 100, 0),  # Dark green shadow
            "glow_enabled": True,
            "glow_radius": 8,
            "glow_intensity": 0.4,
            "duration": 2.0
        },
        
        "curved_dotted_arrow": {
            "path_type": "curved",
            "points": [(50, 450), (256, 80), (462, 450)],  # Control points for Bezier curve
            "color": (255, 100, 100),  # Red
            "line_type": "dotted",
            "dot_size": 4,
            "gap_size": 8,
            "arrowhead_size": 12,
            "shadow_enabled": True,
            "shadow_offset": 3,
            "shadow_color": (100, 30, 30),  # Dark red shadow
            "glow_enabled": True,
            "glow_radius": 6,
            "glow_intensity": 0.5,
            "duration": 3.0
        },
        
        "arc_arrow": {
            "path_type": "arc",
            "points": [(120, 400), (392, 112)],
            "center": (256, 256),
            "clockwise": False,
            "color": (100, 100, 255),  # Blue
            "line_type": "solid",
            "line_width": 3,
            "arrowhead_size": 12,
            "shadow_enabled": True,
            "shadow_offset": 5,
            "shadow_color": (30, 30, 100),  # Dark blue shadow
            "glow_enabled": True,
            "glow_radius": 10,
            "glow_intensity": 0.3,
            "duration": 2.5
        },
        
        # Static display examples (no animation, just show full arrow)
        "static_glowing_arrow": {
            "path_type": "curved",
            "points": [(80, 100), (256, 256), (432, 412)],
            "color": (255, 255, 0),  # Yellow
            "line_type": "solid",
            "line_width": 5,
            "arrowhead_size": 20,
            "shadow_enabled": True,
            "shadow_offset": 6,
            "shadow_color": (120, 120, 0),
            "glow_enabled": True,
            "glow_radius": 12,
            "glow_intensity": 0.6,
            "static_display": True,  # Show full arrow immediately
            "duration": 3.0
        },
        
        "no_points_example": {
            # No points defined - should create default arrow
            "color": (255, 0, 255),  # Magenta
            "line_type": "solid",
            "line_width": 4,
            "arrowhead_size": 15,
            "glow_enabled": True,
            "glow_radius": 8,
            "glow_intensity": 0.5,
            "duration": 2.0
        },
        
        # Extensive dotted examples with glow
        "dotted_straight_thick": {
            "path_type": "straight",
            "points": [(100, 100), (412, 100)],
            "color": (255, 255, 0),  # Yellow
            "line_type": "dotted",
            "dot_size": 6,
            "gap_size": 10,
            "arrowhead_size": 18,
            "shadow_enabled": True,
            "shadow_offset": 4,
            "shadow_color": (120, 120, 0),  # Dark yellow shadow
            "glow_enabled": True,
            "glow_radius": 7,
            "glow_intensity": 0.4,
            "duration": 2.0
        },
        
        "dotted_curved_fine": {
            "path_type": "curved",
            "points": [(80, 200), (256, 350), (432, 200)],
            "color": (255, 0, 255),  # Magenta
            "line_type": "dotted",
            "dot_size": 2,
            "gap_size": 4,
            "arrowhead_size": 10,
            "shadow_enabled": True,
            "shadow_offset": 2,
            "shadow_color": (80, 0, 80),  # Dark magenta shadow
            "glow_enabled": True,
            "glow_radius": 4,
            "glow_intensity": 0.6,
            "duration": 2.5
        },
        
        "dotted_arc_medium": {
            "path_type": "arc",
            "points": [(180, 350), (332, 162)],
            "center": (256, 256),
            "clockwise": True,
            "color": (0, 255, 255),  # Cyan
            "line_type": "dotted",
            "dot_size": 4,
            "gap_size": 6,
            "arrowhead_size": 14,
            "shadow_enabled": True,
            "shadow_offset": 3,
            "shadow_color": (0, 80, 80),  # Dark cyan shadow
            "glow_enabled": True,
            "glow_radius": 6,
            "glow_intensity": 0.5,
            "duration": 3.0
        },
        
        "multiple_arrows": [
            {
                "path_type": "straight",
                "points": [(40, 160), (472, 160)],
                "color": (255, 255, 0),  # Yellow
                "line_type": "solid",
                "line_width": 3,
                "arrowhead_size": 12,
                "shadow_enabled": True,
                "shadow_offset": 3,
                "shadow_color": (100, 100, 0),
                "glow_enabled": True,
                "glow_radius": 5,
                "glow_intensity": 0.3,
                "start_time": 0,
                "duration": 2.0
            },
            {
                "path_type": "curved",
                "points": [(80, 400), (256, 200), (432, 400)],
                "color": (255, 0, 255),  # Magenta
                "line_type": "dotted",
                "dot_size": 3,
                "gap_size": 6,
                "arrowhead_size": 12,
                "shadow_enabled": True,
                "shadow_offset": 4,
                "shadow_color": (80, 0, 80),
                "glow_enabled": True,
                "glow_radius": 6,
                "glow_intensity": 0.4,
                "start_time": 1.0,
                "duration": 2.5
            },
            {
                "path_type": "arc",
                "points": [(400, 80), (112, 368)],
                "center": (256, 224),
                "clockwise": True,
                "color": (0, 255, 255),  # Cyan
                "line_type": "dotted",
                "dot_size": 2,
                "gap_size": 8,
                "arrowhead_size": 15,
                "shadow_enabled": True,
                "shadow_offset": 5,
                "shadow_color": (0, 60, 60),
                "glow_enabled": True,
                "glow_radius": 8,
                "glow_intensity": 0.5,
                "start_time": 2.0,
                "duration": 2.0
            }
        ]
    }
    
    return examples


def run_arrow_animation_test():
    """Test the arrow animation system"""
    print("🏹 Starting Arrow Trajectory Animation Test")
    print("=" * 50)
    
    # Create animator
    animator = ArrowTrajectoryAnimator(size=(512, 512))
    
    # Get example configurations
    examples = create_example_config()
    
    # Test 1: Single straight arrow with glow
    print("Creating straight arrow animation with glow...")
    straight_clip = animator.animate_arrow(examples["single_straight_arrow"], duration=2.0, fps=30)
    straight_clip.write_videofile("straight_arrow_glow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    # Test 2: Curved dotted arrow with glow
    print("Creating curved dotted arrow animation with glow...")
    curved_clip = animator.animate_arrow(examples["curved_dotted_arrow"], duration=3.0, fps=30)
    curved_clip.write_videofile("curved_arrow_glow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    # Test 3: Arc arrow with glow
    print("Creating arc arrow animation with glow...")
    arc_clip = animator.animate_arrow(examples["arc_arrow"], duration=2.5, fps=30)
    arc_clip.write_videofile("arc_arrow_glow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    # Test 4: Static glowing arrow (no animation)
    print("Creating static glowing arrow...")
    static_clip = animator.animate_arrow(examples["static_glowing_arrow"], duration=3.0, fps=30)
    static_clip.write_videofile("static_glowing_arrow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    # Test 5: No points example (default arrow)
    print("Creating arrow with no points (default)...")
    no_points_clip = animator.animate_arrow(examples["no_points_example"], duration=2.0, fps=30)
    no_points_clip.write_videofile("no_points_default_512x512.mp4", fps=30, verbose=False, logger=None)
    
    # Test 6: Dotted examples with glow
    print("Creating thick dotted arrow animation with glow...")
    dotted_thick_clip = animator.animate_arrow(examples["dotted_straight_thick"], duration=2.0, fps=30)
    dotted_thick_clip.write_videofile("dotted_thick_glow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    print("Creating fine dotted curved arrow animation with glow...")
    dotted_fine_clip = animator.animate_arrow(examples["dotted_curved_fine"], duration=2.5, fps=30)
    dotted_fine_clip.write_videofile("dotted_fine_curved_glow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    print("Creating medium dotted arc arrow animation with glow...")
    dotted_arc_clip = animator.animate_arrow(examples["dotted_arc_medium"], duration=3.0, fps=30)
    dotted_arc_clip.write_videofile("dotted_arc_medium_glow_512x512.mp4", fps=30, verbose=False, logger=None)
    
    # Test 7: Multiple arrows with glow
    print("Creating multiple arrows animation with glow...")
    multi_clip = animator.create_multiple_arrows(examples["multiple_arrows"], total_duration=5.0, fps=30)
    multi_clip.write_videofile("multiple_arrows_glow_512x512.mp4", fps=30, verbose=False, logger=None)
run_arrow_animation_test()