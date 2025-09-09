#!/usr/bin/env python3
"""
Simple Audio Level Measurement Tool
Prints audio levels at regular intervals from video/audio files
"""

import sys
import numpy as np
from pathlib import Path

try:
    from moviepy import VideoFileClip, AudioFileClip
except ImportError:
    try:
        from moviepy.video.io.VideoFileClip import VideoFileClip
        from moviepy.audio.io.AudioFileClip import AudioFileClip
    except ImportError:
        try:
            from moviepy.editor import VideoFileClip, AudioFileClip
        except ImportError:
            print("Error: MoviePy not installed. Please install with: pip install moviepy")
            sys.exit(1)


def format_time(seconds):
    """Format seconds to MM:SS.S format"""
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes:02d}:{secs:04.1f}"


def calculate_rms(samples):
    """Calculate RMS (Root Mean Square) of audio samples"""
    if len(samples) == 0:
        return 0
    return np.sqrt(np.mean(samples**2))


def calculate_db(rms_value):
    """Convert RMS to dB"""
    if rms_value == 0:
        return -100  # Represent silence as -100 dB
    return 20 * np.log10(rms_value)


def create_visual_bar(db_value, min_db=-60, max_db=0, width=20):
    """Create a visual bar representation of the audio level"""
    # Normalize dB value to 0-1 range
    if db_value <= min_db:
        normalized = 0
    elif db_value >= max_db:
        normalized = 1
    else:
        normalized = (db_value - min_db) / (max_db - min_db)
    
    # Create bar
    filled = int(normalized * width)
    bar = '█' * filled + '░' * (width - filled)
    
    # Add color codes for terminal (optional)
    if db_value < -40:  # Very quiet
        color = '\033[91m'  # Red
    elif db_value < -20:  # Quiet
        color = '\033[93m'  # Yellow
    else:  # Normal
        color = '\033[92m'  # Green
    
    reset = '\033[0m'
    return f"{color}{bar}{reset}"


def analyze_audio_simple(file_path, interval=0.5):
    """
    Analyze audio levels at regular intervals
    
    Args:
        file_path: Path to video or audio file
        interval: Time interval in seconds for measurements
    """
    try:
        # Load file
        ext = Path(file_path).suffix.lower()
        print(f"Loading: {file_path}")
        
        if ext in ['.mp4', '.avi', '.mov', '.mkk', '.webm']:
            clip = VideoFileClip(file_path)
            if clip.audio is None:
                print("Error: No audio track in video")
                return
            audio = clip.audio
        elif ext in ['.mp3', '.wav', '.m4a', '.aac', '.flac']:
            audio = AudioFileClip(file_path)
        else:
            print(f"Unsupported format: {ext}")
            return
        
        # Get audio properties
        sample_rate = audio.fps
        duration = audio.duration
        
        print(f"\nAudio Info:")
        print(f"Duration: {format_time(duration)} ({duration:.1f} seconds)")
        print(f"Sample Rate: {sample_rate} Hz")
        print(f"Interval: {interval} seconds")
        print()
        
        # Print header
        print("=" * 70)
        print(f"{'Time':<10} | {'RMS':<8} | {'Peak':<8} | {'dB':<8} | {'Level':<20} | Status")
        print("=" * 70)
        
        # Analyze in intervals
        time_points = np.arange(0, duration, interval)
        
        # Store all measurements for statistics
        all_rms = []
        all_db = []
        low_sections = []
        
        for t in time_points:
            # Get audio segment
            start_time = t
            end_time = min(t + interval, duration)
            
            try:
                # Extract audio samples for this interval
                # Get samples at specific time points
                n_samples = int((end_time - start_time) * sample_rate)
                samples = []
                
                # Sample at regular intervals within the window
                sample_times = np.linspace(start_time, end_time, min(n_samples, 1000))
                for st in sample_times:
                    try:
                        frame = audio.get_frame(st)
                        if isinstance(frame, np.ndarray):
                            if len(frame.shape) > 0:
                                samples.append(np.mean(frame))  # Handle stereo by averaging
                            else:
                                samples.append(frame)
                    except:
                        continue
                
                if not samples:
                    continue
                    
                samples = np.array(samples)
                
                # Calculate metrics
                rms = calculate_rms(samples)
                peak = np.max(np.abs(samples)) if len(samples) > 0 else 0
                db = calculate_db(rms)
                
                # Store for statistics
                all_rms.append(rms)
                all_db.append(db)
                
                # Determine status
                if db < -50:
                    status = "SILENCE"
                    low_sections.append(start_time)
                elif db < -40:
                    status = "LOW"
                    low_sections.append(start_time)
                elif db < -20:
                    status = "Normal"
                else:
                    status = "LOUD"
                
                # Create visual bar
                bar = create_visual_bar(db)
                
                # Print row
                print(f"{format_time(start_time):<10} | {rms:>7.4f} | {peak:>7.4f} | {db:>7.1f} | {bar} | {status}")
                
            except Exception as e:
                print(f"Error at {format_time(start_time)}: {e}")
                continue
        
        # Print statistics
        print("=" * 70)
        print("\nSTATISTICS:")
        print("-" * 30)
        
        if all_db:
            avg_db = np.mean(all_db)
            min_db = np.min(all_db)
            max_db = np.max(all_db)
            
            print(f"Average Level: {avg_db:.1f} dB")
            print(f"Minimum Level: {min_db:.1f} dB")
            print(f"Maximum Level: {max_db:.1f} dB")
            print(f"Dynamic Range: {max_db - min_db:.1f} dB")
            
            # Count sections by level
            silence_count = sum(1 for db in all_db if db < -50)
            low_count = sum(1 for db in all_db if -50 <= db < -40)
            normal_count = sum(1 for db in all_db if -40 <= db < -20)
            loud_count = sum(1 for db in all_db if db >= -20)
            
            total_segments = len(all_db)
            print(f"\nLevel Distribution:")
            print(f"  Silence (<-50 dB): {silence_count}/{total_segments} ({100*silence_count/total_segments:.1f}%)")
            print(f"  Low (-50 to -40 dB): {low_count}/{total_segments} ({100*low_count/total_segments:.1f}%)")
            print(f"  Normal (-40 to -20 dB): {normal_count}/{total_segments} ({100*normal_count/total_segments:.1f}%)")
            print(f"  Loud (>-20 dB): {loud_count}/{total_segments} ({100*loud_count/total_segments:.1f}%)")
            
            if low_sections:
                print(f"\n⚠️  Found {len(low_sections)} sections with low/no audio")
                print("Consider removing sections starting at:")
                for i, t in enumerate(low_sections[:10]):  # Show first 10
                    print(f"  - {format_time(t)}")
                if len(low_sections) > 10:
                    print(f"  ... and {len(low_sections) - 10} more")
        
        # Cleanup
        audio.close()
        if 'clip' in locals():
            clip.close()
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Simple Audio Level Analyzer")
        print("Usage: python simple_audio_levels.py <video/audio_file> [interval_seconds]")
        print("\nExample:")
        print("  python simple_audio_levels.py video.mp4")
        print("  python simple_audio_levels.py video.mp4 1.0  # Check every 1 second")
        print("  python simple_audio_levels.py audio.mp3 0.25  # Check every 0.25 seconds")
        sys.exit(1)
    
    file_path = sys.argv[1]
    interval = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    
    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    
    analyze_audio_simple(file_path, interval)


if __name__ == "__main__":
    main()