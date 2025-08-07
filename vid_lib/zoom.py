"""
Smart Stateful Zoom System
==========================

Intelligent zoom system that:
- Tracks current zoom state
- 1.0 = standard reference (no zoom)
- Smoothly transitions between any zoom levels
- Handles sequences of static and dynamic operations
- Advanced easing with ease in/out options

Example:
- Currently at 0.5 zoom → next 1.0 → zooms IN
- Currently at 2.0 zoom → next 1.0 → zooms OUT
- Currently at 1.0 zoom → next 0.5 → zooms OUT to show more
"""

import numpy as np
from moviepy.editor import VideoFileClip
from typing import Dict, Any, Tuple, List, Union
from PIL import Image
import math


def ensure_uint8_frame(frame: np.ndarray) -> np.ndarray:
    """
    Ensure frame is in uint8 format for PIL compatibility.
    
    Args:
        frame: Input frame array
        
    Returns:
        Frame converted to uint8 format
    """
    if frame.dtype == np.float64 or frame.dtype == np.float32:
        # Assume float values are in range 0.0-1.0, convert to 0-255
        # Clamp values to ensure they're in valid range
        frame = np.clip(frame, 0.0, 1.0)
        return (frame * 255).astype(np.uint8)
    elif frame.dtype != np.uint8:
        # Convert any other dtype to uint8, clamp to valid range
        frame = np.clip(frame, 0, 255)
        return frame.astype(np.uint8)
    else:
        return frame


class SmartZoomProcessor:
    """Smart zoom processor with state tracking and sequence handling."""
    
    def __init__(self, initial_zoom: float = 1.0):
        """
        Initialize with starting zoom level.
        
        Args:
            initial_zoom: Starting zoom level (1.0 = standard reference)
        """
        self.current_zoom = initial_zoom
        self.zoom_history = []
    
    def apply_zoom_sequence(self, 
                           clip: VideoFileClip,
                           zoom_sequence: List[Dict[str, Any]]) -> VideoFileClip:
        """
        Apply a sequence of zoom operations.
        
        Args:
            clip: Input video clip
            zoom_sequence: List of zoom operations
            
        Zoom operation format:
        {
            'time': 2.0,                    # When to apply
            'zoom': 1.5,                    # Target zoom level
            'center': (0.5, 0.5),          # Zoom center
            'type': 'dynamic',             # 'static' or 'dynamic'
            'duration': 1.0,               # For dynamic only
            'speed': 'ease_in_out'         # Animation curve
        }
        """
        # Sort sequence by time
        sorted_sequence = sorted(zoom_sequence, key=lambda x: x['time'])
        
        # Build complete zoom timeline
        w, h = clip.size
        
        def sequence_zoom_transform(get_frame, t):
            frame = get_frame(t)
            zoom_factor, center = self._get_zoom_at_time(t, sorted_sequence)
            
            if zoom_factor == 1.0:
                return frame
            
            return self._apply_zoom_to_frame(frame, zoom_factor, center, (w, h))
        
        return clip.fl(sequence_zoom_transform)
    
    def _get_zoom_at_time(self, t: float, sequence: List[Dict]) -> Tuple[float, Tuple[float, float]]:
        """Calculate zoom and center at given time based on sequence."""
        current_zoom = self.current_zoom
        current_center = (0.5, 0.5)
        
        # Find which zoom operations affect this time
        active_ops = []
        for i, op in enumerate(sequence):
            op_start = op['time']
            
            if op['type'] == 'static':
                # Static zoom starts at time and continues until next operation
                if i < len(sequence) - 1:
                    next_op_time = sequence[i + 1]['time']
                    if op_start <= t < next_op_time:
                        return op['zoom'], op.get('center', (0.5, 0.5))
                else:
                    # Last operation
                    if t >= op_start:
                        return op['zoom'], op.get('center', (0.5, 0.5))
            
            elif op['type'] == 'dynamic':
                duration = op.get('duration', 1.0)
                op_end = op_start + duration
                
                if op_start <= t <= op_end:
                    # Find the previous zoom level
                    prev_zoom = current_zoom
                    prev_center = current_center
                    
                    # Look for previous operation
                    for j in range(i - 1, -1, -1):
                        prev_op = sequence[j]
                        if prev_op['time'] <= op_start:
                            prev_zoom = prev_op['zoom']
                            prev_center = prev_op.get('center', (0.5, 0.5))
                            break
                    
                    # Calculate animation progress
                    progress = (t - op_start) / duration
                    progress = self._apply_easing(progress, op.get('speed', 'smooth'))
                    
                    # Interpolate zoom and center
                    target_zoom = op['zoom']
                    target_center = op.get('center', (0.5, 0.5))
                    
                    current_zoom = prev_zoom + (target_zoom - prev_zoom) * progress
                    center_x = prev_center[0] + (target_center[0] - prev_center[0]) * progress
                    center_y = prev_center[1] + (target_center[1] - prev_center[1]) * progress
                    current_center = (center_x, center_y)
                    
                    return current_zoom, current_center
                
                elif t > op_end:
                    # After dynamic operation, use final values
                    current_zoom = op['zoom']
                    current_center = op.get('center', (0.5, 0.5))
        
        return current_zoom, current_center
    
    def smart_zoom_to(self, 
                     clip: VideoFileClip,
                     time: float,
                     target_zoom: float,
                     center: Tuple[float, float] = (0.5, 0.5),
                     duration: float = 1.0,
                     speed: str = 'smooth') -> VideoFileClip:
        """
        Smart zoom to target level from current zoom state.
        
        Args:
            clip: Input video clip
            time: When to start zoom
            target_zoom: Target zoom level (1.0 = standard reference)
            center: Zoom center
            duration: Animation duration
            speed: Animation curve
        """
        zoom_sequence = [{
            'time': time,
            'zoom': target_zoom,
            'center': center,
            'type': 'dynamic',
            'duration': duration,
            'speed': speed
        }]
        
        result = self.apply_zoom_sequence(clip, zoom_sequence)
        self.current_zoom = target_zoom  # Update state
        return result
    
    def static_zoom_hold(self,
                        clip: VideoFileClip,
                        time: float,
                        zoom_level: float,
                        center: Tuple[float, float] = (0.5, 0.5)) -> VideoFileClip:
        """
        Hold at specific zoom level from time onwards.
        
        Args:
            clip: Input video clip
            time: When to start holding
            zoom_level: Zoom level to hold at
            center: Zoom center
        """
        zoom_sequence = [{
            'time': time,
            'zoom': zoom_level,
            'center': center,
            'type': 'static'
        }]
        
        result = self.apply_zoom_sequence(clip, zoom_sequence)
        self.current_zoom = zoom_level  # Update state
        return result
    
    def zoom_reset(self,
                  clip: VideoFileClip,
                  time: float,
                  duration: float = 1.0,
                  speed: str = 'ease_out') -> VideoFileClip:
        """
        Reset zoom to standard reference (1.0) from current state.
        
        Args:
            clip: Input video clip
            time: When to start reset
            duration: Reset animation duration
            speed: Animation curve
        """
        return self.smart_zoom_to(clip, time, 1.0, (0.5, 0.5), duration, speed)
    
    def _apply_easing(self, progress: float, speed: str) -> float:
        """Apply easing function with enhanced options."""
        progress = max(0.0, min(1.0, progress))  # Clamp to 0-1
        
        if speed == 'linear':
            return progress
        
        elif speed == 'smooth' or speed == 'ease_in_out':
            # Smooth ease in/out
            return progress * progress * (3.0 - 2.0 * progress)
        
        elif speed == 'ease_in':
            # Slow start, accelerate to end
            return progress * progress * progress
        
        elif speed == 'ease_out':
            # Fast start, decelerate to end
            return 1 - (1 - progress) ** 3
        
        elif speed == 'ease_in_strong':
            # Very slow start
            return progress ** 4
        
        elif speed == 'ease_out_strong':
            # Very slow end
            return 1 - (1 - progress) ** 4
        
        elif speed == 'bounce':
            # Bouncy effect
            if progress < 0.5:
                return 2 * progress * progress
            else:
                return 1 - 2 * (1 - progress) * (1 - progress)
        
        elif speed == 'elastic':
            # Elastic spring effect
            if progress == 0 or progress == 1:
                return progress
            return math.pow(2, -10 * progress) * math.sin((progress - 0.1) * 5 * math.pi) + 1
        
        elif speed == 'back':
            # Overshoot then return
            c1 = 1.70158
            c3 = c1 + 1
            return c3 * progress * progress * progress - c1 * progress * progress
        
        elif speed == 'anticipate':
            # Pull back before moving forward
            c1 = 1.70158
            return (c1 + 1) * progress * progress * progress - c1 * progress * progress
        
        else:
            return progress  # Default to linear
    
    def _apply_zoom_to_frame(self, 
                           frame: np.ndarray, 
                           zoom_factor: float, 
                           center_point: Tuple[float, float],
                           original_size: Tuple[int, int]) -> np.ndarray:
        """Apply zoom effect to a single frame."""
        if zoom_factor == 1.0:
            return frame
        
        h, w = frame.shape[:2]
        
        # Calculate crop region
        new_w = int(w / zoom_factor)
        new_h = int(h / zoom_factor)
        
        # Calculate center position
        center_x = int(w * center_point[0])
        center_y = int(h * center_point[1])
        
        # Calculate crop bounds
        x1 = max(0, center_x - new_w // 2)
        y1 = max(0, center_y - new_h // 2)
        x2 = min(w, x1 + new_w)
        y2 = min(h, y1 + new_h)
        
        # Adjust if crop goes out of bounds
        if x2 - x1 < new_w:
            x1 = max(0, x2 - new_w)
        if y2 - y1 < new_h:
            y1 = max(0, y2 - new_h)
        
        # Crop frame
        cropped_frame = frame[y1:y2, x1:x2]
        
        # Ensure frame is in correct format for PIL
        cropped_frame = ensure_uint8_frame(cropped_frame)
        
        # Resize back to original dimensions
        pil_image = Image.fromarray(cropped_frame)
        resized = pil_image.resize((w, h), Image.LANCZOS)
        
        return np.array(resized)
    
    def get_current_zoom(self) -> float:
        """Get current zoom level."""
        return self.current_zoom
    
    def set_current_zoom(self, zoom_level: float):
        """Set current zoom level."""
        self.current_zoom = zoom_level


# Helper function for quick zoom sequences
def create_zoom_sequence(operations: List[Tuple]) -> List[Dict[str, Any]]:
    """
    Create zoom sequence from simplified tuples.
    
    Args:
        operations: List of tuples in format:
        (time, zoom, type, duration, speed, center_x, center_y)
        
    Example:
        [(2.0, 1.5, 'dynamic', 1.0, 'ease_in', 0.5, 0.5),
         (5.0, 2.0, 'static', None, None, 0.7, 0.3)]
    """
    sequence = []
    
    for op in operations:
        if len(op) >= 3:
            zoom_op = {
                'time': op[0],
                'zoom': op[1],
                'type': op[2],
                'center': (op[5] if len(op) > 5 else 0.5, 
                          op[6] if len(op) > 6 else 0.5)
            }
            
            if op[2] == 'dynamic' and len(op) > 3:
                zoom_op['duration'] = op[3] if op[3] is not None else 1.0
                zoom_op['speed'] = op[4] if len(op) > 4 and op[4] is not None else 'smooth'
            
            sequence.append(zoom_op)
    
    return sequence


# Usage Examples
def example_zoom_sequences():
    """Example zoom sequences showing different patterns."""
    
    # Example 1: Progressive zoom in
    zoom_in_sequence = [
        {'time': 0.0, 'zoom': 1.0, 'center': (0.5, 0.5), 'type': 'static'},
        {'time': 2.0, 'zoom': 1.5, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration': 1.0, 'speed': 'ease_in'},
        {'time': 5.0, 'zoom': 2.0, 'center': (0.7, 0.3), 'type': 'dynamic', 'duration': 1.5, 'speed': 'smooth'},
        {'time': 8.0, 'zoom': 1.0, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration': 2.0, 'speed': 'ease_out'}
    ]
    
    # Example 2: Mixed static and dynamic
    mixed_sequence = [
        {'time': 1.0, 'zoom': 0.8, 'center': (0.5, 0.5), 'type': 'static'},
        {'time': 3.0, 'zoom': 1.2, 'center': (0.6, 0.4), 'type': 'dynamic', 'duration': 1.0, 'speed': 'bounce'},
        {'time': 6.0, 'zoom': 1.8, 'center': (0.3, 0.7), 'type': 'static'},
        {'time': 9.0, 'zoom': 1.0, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration': 1.5, 'speed': 'elastic'}
    ]
    
    # Example 3: Using simplified tuple format
    simple_sequence = create_zoom_sequence([
        (0.0, 1.0, 'static', None, None, 0.5, 0.5),
        (2.0, 1.8, 'dynamic', 1.0, 'ease_in', 0.7, 0.3),
        (5.0, 0.6, 'dynamic', 1.5, 'ease_out', 0.5, 0.5),
        (8.0, 1.0, 'static', None, None, 0.5, 0.5)
    ])
    
    return {
        'progressive_zoom': zoom_in_sequence,
        'mixed_operations': mixed_sequence,
        'simple_format': simple_sequence
    }


if __name__ == "__main__":
    print("Smart Stateful Zoom System Ready!")
    print("\nKey Features:")
    print("• 1.0 = standard reference (no zoom)")
    print("• Tracks current zoom state")
    print("• Smooth transitions between any zoom levels")
    print("• Static (hold) and dynamic (animate) operations")
    print("• Advanced easing: ease_in, ease_out, ease_in_out, bounce, elastic, etc.")
    print("\nSpeed options:")
    print("linear, smooth, ease_in, ease_out, ease_in_strong, ease_out_strong,")
    print("bounce, elastic, back, anticipate")