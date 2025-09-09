#!/usr/bin/env python3
"""
Safe Batch Audio Analyzer with Black Screen Fix
Handles codec issues and provides better compatibility
"""

import os
import sys
import json
import subprocess
import numpy as np
from pathlib import Path
from datetime import datetime
import argparse

try:
    from moviepy import VideoFileClip, AudioFileClip
except ImportError:
    try:
        from moviepy.video.io.VideoFileClip import VideoFileClip
        from moviepy.audio.io.AudioFileClip import AudioFileClip
    except ImportError:
        from moviepy.editor import VideoFileClip, AudioFileClip


def format_time(seconds):
    """Format seconds to MM:SS.S format"""
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes:02d}:{secs:04.1f}"


def calculate_db(samples):
    """Calculate dB level from samples"""
    if len(samples) == 0:
        return -100
    rms = np.sqrt(np.mean(samples**2))
    if rms == 0:
        return -100
    return 20 * np.log10(rms)


def analyze_video_audio(file_path, interval=0.2, silence_threshold=-50):
    """Analyze audio levels in video"""
    print(f"  Analyzing: {os.path.basename(file_path)} (interval: {interval}s)")
    
    try:
        clip = VideoFileClip(file_path)
        if clip.audio is None:
            print("    No audio track found")
            return None, 0
        
        audio = clip.audio
        sample_rate = audio.fps
        duration = audio.duration
        
        silence_sections = []
        current_silence_start = None
        
        time_points = np.arange(0, duration, interval)
        
        for t in time_points:
            start_time = t
            end_time = min(t + interval, duration)
            
            try:
                # Get audio samples
                samples = []
                n_samples = min(100, int((end_time - start_time) * sample_rate))
                sample_times = np.linspace(start_time, end_time, n_samples)
                
                for st in sample_times:
                    try:
                        frame = audio.get_frame(st)
                        if isinstance(frame, np.ndarray):
                            samples.append(np.mean(frame) if len(frame.shape) > 0 else frame)
                    except:
                        continue
                
                if samples:
                    db = calculate_db(np.array(samples))
                    
                    if db < silence_threshold:
                        if current_silence_start is None:
                            current_silence_start = start_time
                    else:
                        if current_silence_start is not None:
                            silence_sections.append({
                                "start": current_silence_start,
                                "end": start_time,
                                "duration": start_time - current_silence_start
                            })
                            current_silence_start = None
            except:
                continue
        
        # Handle remaining silence
        if current_silence_start is not None:
            silence_sections.append({
                "start": current_silence_start,
                "end": duration,
                "duration": duration - current_silence_start
            })
        
        clip.close()
        return silence_sections, duration
        
    except Exception as e:
        print(f"    Error: {e}")
        return None, 0


def remove_silence_safe(video_path, silence_sections, output_path, min_keep_duration=0.5, use_reencode=True):
    """Remove silence with safe re-encoding to avoid black screen issues"""
    
    import tempfile
    
    if not silence_sections:
        print("    No silence to remove")
        return False
    
    try:
        # Get video info first
        probe_cmd = [
            'ffprobe', '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=codec_name,width,height,r_frame_rate',
            '-of', 'json',
            video_path
        ]
        
        probe_result = subprocess.run(probe_cmd, capture_output=True, text=True)
        video_info = json.loads(probe_result.stdout) if probe_result.returncode == 0 else {}
        
        # Get duration from MoviePy
        clip = VideoFileClip(video_path)
        duration = clip.duration
        clip.close()
        
        # Calculate sections to keep
        sections_to_remove = [(s["start"], s["end"]) for s in silence_sections]
        sections_to_remove.sort(key=lambda x: x[0])
        
        # Merge overlapping sections
        merged_remove = []
        for start, end in sections_to_remove:
            if merged_remove and start <= merged_remove[-1][1]:
                merged_remove[-1] = (merged_remove[-1][0], max(merged_remove[-1][1], end))
            else:
                merged_remove.append((start, end))
        
        # Calculate sections to keep
        sections_to_keep = []
        current_pos = 0
        
        for remove_start, remove_end in merged_remove:
            if current_pos < remove_start:
                if remove_start - current_pos >= min_keep_duration:
                    sections_to_keep.append((current_pos, remove_start))
            current_pos = remove_end
        
        if current_pos < duration:
            if duration - current_pos >= min_keep_duration:
                sections_to_keep.append((current_pos, duration))
        
        if not sections_to_keep:
            print("    No content left after removing silence")
            return False
        
        print(f"    Keeping {len(sections_to_keep)} sections, removing {len(merged_remove)} silence sections")
        
        # Process video
        temp_dir = tempfile.mkdtemp()
        temp_files = []
        
        try:
            # Extract segments with re-encoding for safety
            for i, (start, end) in enumerate(sections_to_keep):
                temp_file = os.path.join(temp_dir, f"segment_{i:04d}.mp4")
                temp_files.append(temp_file)
                
                if use_reencode:
                    # Safe re-encoding to avoid black frames
                    cmd = [
                        'ffmpeg', '-y', '-loglevel', 'error',
                        '-accurate_seek',  # Accurate seeking
                        '-ss', str(start),
                        '-i', video_path,
                        '-t', str(end - start),
                        '-c:v', 'libx264',     # Re-encode video
                        '-preset', 'medium',    # Balance speed/quality
                        '-crf', '18',          # High quality
                        '-c:a', 'aac',         # Re-encode audio
                        '-b:a', '192k',        # Good audio quality
                        '-pix_fmt', 'yuv420p', # Compatibility
                        '-movflags', '+faststart',  # Better streaming
                        temp_file
                    ]
                else:
                    # Try copy first (faster but may cause issues)
                    cmd = [
                        'ffmpeg', '-y', '-loglevel', 'error',
                        '-ss', str(start),
                        '-i', video_path,
                        '-t', str(end - start),
                        '-c', 'copy',
                        '-avoid_negative_ts', 'make_zero',
                        temp_file
                    ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    if not use_reencode:
                        # Retry with re-encoding
                        print(f"    Segment {i} failed with copy, trying re-encode...")
                        cmd = [
                            'ffmpeg', '-y', '-loglevel', 'error',
                            '-ss', str(start),
                            '-i', video_path,
                            '-t', str(end - start),
                            '-c:v', 'libx264',
                            '-preset', 'fast',
                            '-crf', '18',
                            '-c:a', 'aac',
                            '-pix_fmt', 'yuv420p',
                            temp_file
                        ]
                        result = subprocess.run(cmd, capture_output=True, text=True)
                        
                        if result.returncode != 0:
                            raise Exception(f"Failed to extract segment {i}")
                    else:
                        raise Exception(f"Failed to extract segment {i}: {result.stderr}")
            
            # Create concat file
            concat_list = os.path.join(temp_dir, "concat.txt")
            with open(concat_list, 'w') as f:
                for temp_file in temp_files:
                    f.write(f"file '{temp_file}'\n")
            
            # Concatenate with re-encoding for safety
            print("    Concatenating segments...")
            if use_reencode:
                cmd = [
                    'ffmpeg', '-y', '-loglevel', 'error',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', concat_list,
                    '-c:v', 'libx264',
                    '-preset', 'medium',
                    '-crf', '18',
                    '-c:a', 'aac',
                    '-b:a', '192k',
                    '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart',
                    output_path
                ]
            else:
                cmd = [
                    'ffmpeg', '-y', '-loglevel', 'error',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', concat_list,
                    '-c', 'copy',
                    output_path
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise Exception(f"Concatenation failed: {result.stderr}")
            
            # Stats
            removed_time = sum(end - start for start, end in merged_remove)
            print(f"    Original: {duration:.1f}s, Removed: {removed_time:.1f}s ({100*removed_time/duration:.1f}%)")
            print(f"    ✓ Saved to: {output_path}")
            
            return True
            
        finally:
            # Cleanup
            for temp_file in temp_files:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            if 'concat_list' in locals() and os.path.exists(concat_list):
                os.remove(concat_list)
            if os.path.exists(temp_dir):
                try:
                    os.rmdir(temp_dir)
                except:
                    pass
        
    except Exception as e:
        print(f"    ✗ Error: {e}")
        return False


def process_folder(input_folder, output_folder=None, interval=0.2, silence_threshold=-50, 
                   safe_mode=True, min_duration=0.5):
    """Process all videos in folder"""
    
    folder = Path(input_folder)
    if not folder.exists():
        print(f"Error: Folder not found: {input_folder}")
        return
    
    # Check ffmpeg
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except:
        print("Error: ffmpeg not found. Please install ffmpeg.")
        return
    
    # Output folder
    if output_folder is None:
        output_folder = folder.parent / f"{folder.name}_trimmed"
    else:
        output_folder = Path(output_folder)
    
    output_folder.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {output_folder}")
    print(f"Settings:")
    print(f"  - Interval: {interval} seconds")
    print(f"  - Silence threshold: {silence_threshold} dB")
    print(f"  - Safe mode: {'ON (re-encoding)' if safe_mode else 'OFF (copy codec)'}")
    print(f"  - Min segment duration: {min_duration} seconds")
    print("-" * 50)
    
    # Get video files
    extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    files = []
    for ext in extensions:
        files.extend(folder.glob(f"*{ext}"))
    
    if not files:
        print(f"No video files found")
        return
    
    print(f"Found {len(files)} video files\n")
    
    results = []
    
    for i, file_path in enumerate(files, 1):
        print(f"[{i}/{len(files)}] Processing: {file_path.name}")
        
        # Analyze
        silence_sections, duration = analyze_video_audio(
            str(file_path), interval, silence_threshold
        )
        
        if silence_sections is None:
            print("    Skipping - analysis failed")
            results.append({"file": file_path.name, "status": "failed"})
            continue
        
        if not silence_sections:
            print("    Skipping - no silence detected")
            results.append({"file": file_path.name, "status": "no_silence"})
            continue
        
        # Output path
        output_path = output_folder / f"{file_path.stem}_trimmed{file_path.suffix}"
        
        # Remove silence
        success = remove_silence_safe(
            str(file_path), silence_sections, str(output_path), 
            min_keep_duration=min_duration, use_reencode=safe_mode
        )
        
        if success:
            total_silence = sum(s["duration"] for s in silence_sections)
            results.append({
                "file": file_path.name,
                "status": "success",
                "original_duration": duration,
                "silence_removed": total_silence
            })
        else:
            results.append({"file": file_path.name, "status": "failed"})
        
        print()
    
    # Report
    report = {
        "date": datetime.now().isoformat(),
        "settings": {
            "interval": interval,
            "silence_threshold": silence_threshold,
            "safe_mode": safe_mode
        },
        "results": results
    }
    
    report_path = output_folder / "processing_report.json"
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    # Summary
    print("=" * 50)
    print("COMPLETE")
    print("=" * 50)
    success_count = sum(1 for r in results if r["status"] == "success")
    failed_count = sum(1 for r in results if r["status"] == "failed")
    skipped_count = sum(1 for r in results if r["status"] == "no_silence")
    
    print(f"✓ Processed: {success_count}")
    print(f"⊘ Skipped: {skipped_count}")
    print(f"✗ Failed: {failed_count}")
    print(f"Output: {output_folder}")


def main():
    parser = argparse.ArgumentParser(description="Safe batch audio analyzer and silence remover")
    parser.add_argument("input_folder", help="Input folder with videos")
    parser.add_argument("-o", "--output", help="Output folder")
    parser.add_argument("-i", "--interval", type=float, default=0.2,
                       help="Analysis interval in seconds (default: 0.2)")
    parser.add_argument("-t", "--threshold", type=float, default=-50,
                       help="Silence threshold in dB (default: -50)")
    parser.add_argument("--fast", action="store_true",
                       help="Use fast mode (copy codec, may cause black screens)")
    parser.add_argument("-m", "--min-duration", type=float, default=0.5,
                       help="Minimum segment duration in seconds (default: 0.5)")
    
    args = parser.parse_args()
    
    process_folder(
        args.input_folder,
        args.output,
        interval=args.interval,
        silence_threshold=args.threshold,
        safe_mode=not args.fast,  # Safe mode by default
        min_duration=args.min_duration
    )


if __name__ == "__main__":
    main()