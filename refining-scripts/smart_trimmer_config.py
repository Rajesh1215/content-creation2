#!/usr/bin/env python3
"""
Smart Video Trimmer with Hardcoded Configuration
Edit the settings below and run the script
"""

# ============ CONFIGURATION - EDIT THESE VALUES ============
INPUT_FOLDER = "/Users/rajeshkammaluri/mine/content_creation2/rawphotages/"
OUTPUT_FOLDER = "/Users/rajeshkammaluri/mine/content_creation2/rawphotages/trimmed"

# Edge Settings (beginning and end of video)
EDGE_DURATION = 1.5        # How many seconds from start/end are considered "edges"
EDGE_INTERVAL = 0.1        # Analysis precision for edges (seconds) - smaller = more precise
EDGE_THRESHOLD = -45       # dB threshold for edge silence (lower = more aggressive)

# Middle Settings (main content area)
MIDDLE_INTERVAL = 0.5      # Analysis precision for middle (seconds) - can be larger/faster
MIDDLE_THRESHOLD = 0       # dB threshold for middle (0 = no trimming, -60 = gentle)

# General Settings
MIN_SEGMENT_DURATION = 0.25 # Minimum length to keep a segment (seconds)
TRIM_EDGES_ONLY = True     # Only trim edges, ignore middle entirely
SAFE_MODE = True           # Re-encode video (prevents black screens)

# Output Settings
SAVE_REPORT = True         # Save processing report JSON
VERBOSE = True             # Print detailed progress
# ===========================================================

import os
import sys
import json
import subprocess
import numpy as np
from pathlib import Path
from datetime import datetime
import tempfile

try:
    from moviepy import VideoFileClip, AudioFileClip
except ImportError:
    try:
        from moviepy.video.io.VideoFileClip import VideoFileClip
        from moviepy.audio.io.AudioFileClip import AudioFileClip
    except ImportError:
        from moviepy.editor import VideoFileClip, AudioFileClip


def print_config():
    """Print current configuration"""
    print("=" * 60)
    print("SMART VIDEO TRIMMER - CONFIGURATION")
    print("=" * 60)
    print(f"Input folder: {INPUT_FOLDER}")
    print(f"Output folder: {OUTPUT_FOLDER}")
    print()
    print("EDGE SETTINGS (start/end of videos):")
    print(f"  Edge duration: {EDGE_DURATION} seconds from start/end")
    print(f"  Edge interval: {EDGE_INTERVAL} seconds (analysis precision)")
    print(f"  Edge threshold: {EDGE_THRESHOLD} dB")
    print()
    print("MIDDLE SETTINGS (main content):")
    print(f"  Middle interval: {MIDDLE_INTERVAL} seconds (analysis precision)")
    if MIDDLE_THRESHOLD == 0:
        print(f"  Middle threshold: NO TRIMMING (preserve all middle content)")
    else:
        print(f"  Middle threshold: {MIDDLE_THRESHOLD} dB")
    print()
    print("PROCESSING SETTINGS:")
    print(f"  Trim edges only: {TRIM_EDGES_ONLY}")
    print(f"  Min segment duration: {MIN_SEGMENT_DURATION} seconds")
    print(f"  Safe mode (re-encoding): {SAFE_MODE}")
    print("=" * 60)


def calculate_db(samples):
    """Calculate dB level from samples"""
    if len(samples) == 0:
        return -100
    rms = np.sqrt(np.mean(samples**2))
    if rms == 0:
        return -100
    return 20 * np.log10(rms)


def analyze_video_smart(file_path):
    """Analyze video with different settings for edges vs middle"""
    if VERBOSE:
        print(f"  Analyzing: {os.path.basename(file_path)}")
    
    try:
        clip = VideoFileClip(file_path)
        if clip.audio is None:
            if VERBOSE:
                print("    No audio track found")
            return None, 0
        
        audio = clip.audio
        sample_rate = audio.fps
        duration = audio.duration
        
        if VERBOSE:
            print(f"    Duration: {duration:.1f}s, analyzing with smart intervals...")
        
        # Define regions
        edge_start_end = min(EDGE_DURATION, duration / 3)  # Don't make edges too big
        middle_start = edge_start_end
        middle_end = duration - edge_start_end
        
        if VERBOSE:
            print(f"    Edges: 0-{edge_start_end:.1f}s and {middle_end:.1f}-{duration:.1f}s")
            print(f"    Middle: {middle_start:.1f}s-{middle_end:.1f}s")
        
        silence_sections = []
        
        # Analyze start edge
        if VERBOSE:
            print("    Analyzing start edge...")
        silence_sections.extend(
            analyze_region(audio, 0, edge_start_end, EDGE_INTERVAL, EDGE_THRESHOLD, "start_edge")
        )
        
        # Analyze middle (only if not trimming edges only)
        if not TRIM_EDGES_ONLY and MIDDLE_THRESHOLD != 0 and middle_start < middle_end:
            if VERBOSE:
                print("    Analyzing middle section...")
            silence_sections.extend(
                analyze_region(audio, middle_start, middle_end, MIDDLE_INTERVAL, MIDDLE_THRESHOLD, "middle")
            )
        elif VERBOSE:
            print("    Skipping middle analysis (edges only or no middle trimming)")
        
        # Analyze end edge
        if middle_end < duration:
            if VERBOSE:
                print("    Analyzing end edge...")
            silence_sections.extend(
                analyze_region(audio, middle_end, duration, EDGE_INTERVAL, EDGE_THRESHOLD, "end_edge")
            )
        
        clip.close()
        
        if VERBOSE:
            total_silence = sum(s["duration"] for s in silence_sections)
            print(f"    Found {len(silence_sections)} silence sections totaling {total_silence:.1f}s")
        
        return silence_sections, duration
        
    except Exception as e:
        if VERBOSE:
            print(f"    Error: {e}")
        return None, 0


def analyze_region(audio, start_time, end_time, interval, threshold, region_name):
    """Analyze a specific region of audio"""
    silence_sections = []
    current_silence_start = None
    
    if start_time >= end_time:
        return silence_sections
    
    time_points = np.arange(start_time, end_time, interval)
    
    for t in time_points:
        window_start = t
        window_end = min(t + interval, end_time)
        
        try:
            # Get audio samples for this window
            samples = []
            n_samples = min(50, int((window_end - window_start) * audio.fps))
            sample_times = np.linspace(window_start, window_end, n_samples)
            
            for st in sample_times:
                try:
                    frame = audio.get_frame(st)
                    if isinstance(frame, np.ndarray):
                        samples.append(np.mean(frame) if len(frame.shape) > 0 else frame)
                except:
                    continue
            
            if samples:
                db = calculate_db(np.array(samples))
                
                if db < threshold:
                    # Silence detected
                    if current_silence_start is None:
                        current_silence_start = window_start
                else:
                    # Non-silence
                    if current_silence_start is not None:
                        # End of silence section
                        duration = window_start - current_silence_start
                        if duration >= MIN_SEGMENT_DURATION:
                            silence_sections.append({
                                "start": current_silence_start,
                                "end": window_start,
                                "duration": duration,
                                "region": region_name,
                                "avg_db": threshold  # Approximation
                            })
                        current_silence_start = None
                        
        except:
            continue
    
    # Handle any remaining silence section
    if current_silence_start is not None:
        duration = end_time - current_silence_start
        if duration >= MIN_SEGMENT_DURATION:
            silence_sections.append({
                "start": current_silence_start,
                "end": end_time,
                "duration": duration,
                "region": region_name,
                "avg_db": threshold
            })
    
    return silence_sections


def remove_silence_safe(video_path, silence_sections, output_path):
    """Remove silence using ffmpeg with safe re-encoding"""
    
    if not silence_sections:
        if VERBOSE:
            print("    No silence to remove")
        return False
    
    try:
        # Get video duration
        clip = VideoFileClip(video_path)
        duration = clip.duration
        clip.close()
        
        # Calculate sections to remove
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
                if remove_start - current_pos >= MIN_SEGMENT_DURATION:
                    sections_to_keep.append((current_pos, remove_start))
            current_pos = remove_end
        
        if current_pos < duration:
            if duration - current_pos >= MIN_SEGMENT_DURATION:
                sections_to_keep.append((current_pos, duration))
        
        if not sections_to_keep:
            if VERBOSE:
                print("    No content left after removing silence")
            return False
        
        if VERBOSE:
            print(f"    Keeping {len(sections_to_keep)} sections, removing {len(merged_remove)} silence sections")
        
        # Process with ffmpeg
        temp_dir = tempfile.mkdtemp()
        temp_files = []
        
        try:
            # Extract segments
            for i, (start, end) in enumerate(sections_to_keep):
                temp_file = os.path.join(temp_dir, f"segment_{i:04d}.mp4")
                temp_files.append(temp_file)
                
                if SAFE_MODE:
                    # Safe re-encoding
                    cmd = [
                        'ffmpeg', '-y', '-loglevel', 'error',
                        '-accurate_seek',
                        '-ss', str(start),
                        '-i', video_path,
                        '-t', str(end - start),
                        '-c:v', 'libx264',
                        '-preset', 'medium',
                        '-crf', '18',
                        '-c:a', 'aac',
                        '-b:a', '192k',
                        '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart',
                        temp_file
                    ]
                else:
                    # Fast copy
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
                    raise Exception(f"Failed to extract segment {i}: {result.stderr}")
            
            # Concatenate
            concat_list = os.path.join(temp_dir, "concat.txt")
            with open(concat_list, 'w') as f:
                for temp_file in temp_files:
                    f.write(f"file '{temp_file}'\n")
            
            if VERBOSE:
                print("    Concatenating segments...")
                
            if SAFE_MODE:
                cmd = [
                    'ffmpeg', '-y', '-loglevel', 'error',
                    '-f', 'concat', '-safe', '0', '-i', concat_list,
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                    '-c:a', 'aac', '-b:a', '192k',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    output_path
                ]
            else:
                cmd = [
                    'ffmpeg', '-y', '-loglevel', 'error',
                    '-f', 'concat', '-safe', '0', '-i', concat_list,
                    '-c', 'copy',
                    output_path
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception(f"Concatenation failed: {result.stderr}")
            
            # Stats
            removed_time = sum(end - start for start, end in merged_remove)
            if VERBOSE:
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
            try:
                os.rmdir(temp_dir)
            except:
                pass
        
    except Exception as e:
        if VERBOSE:
            print(f"    ✗ Error: {e}")
        return False


def process_videos():
    """Main processing function"""
    
    # Print configuration
    print_config()
    
    # Check paths
    input_path = Path(INPUT_FOLDER)
    if not input_path.exists():
        print(f"Error: Input folder not found: {INPUT_FOLDER}")
        return
    
    # Check ffmpeg
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except:
        print("Error: ffmpeg not found. Please install ffmpeg first.")
        return
    
    # Create output folder
    output_path = Path(OUTPUT_FOLDER)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Get video files
    extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    files = []
    for ext in extensions:
        files.extend(input_path.glob(f"*{ext}"))
    
    if not files:
        print(f"No video files found in {INPUT_FOLDER}")
        return
    
    print(f"\nFound {len(files)} video files to process\n")
    
    # Process each file
    results = []
    
    for i, file_path in enumerate(files, 1):
        print(f"[{i}/{len(files)}] Processing: {file_path.name}")
        
        # Analyze
        silence_sections, duration = analyze_video_smart(str(file_path))
        
        if silence_sections is None:
            print("    ❌ Analysis failed")
            results.append({"file": file_path.name, "status": "failed", "error": "analysis failed"})
            continue
        
        if not silence_sections:
            print("    ⚪ No silence detected - copying original file")
            # Copy original file to output folder
            output_file = output_path / f"{file_path.stem}_trimmed{file_path.suffix}"
            
            try:
                import shutil
                shutil.copy2(str(file_path), str(output_file))
                print(f"    ✅ Copied to: {output_file}")
                results.append({"file": file_path.name, "status": "copied_original", "duration": duration})
            except Exception as e:
                print(f"    ❌ Failed to copy: {e}")
                results.append({"file": file_path.name, "status": "copy_failed", "error": str(e)})
            continue
        
        # Output file
        output_file = output_path / f"{file_path.stem}_trimmed{file_path.suffix}"
        
        # Remove silence
        success = remove_silence_safe(str(file_path), silence_sections, str(output_file))
        
        if success:
            total_silence = sum(s["duration"] for s in silence_sections)
            results.append({
                "file": file_path.name,
                "status": "success",
                "original_duration": duration,
                "silence_removed": total_silence,
                "silence_sections": len(silence_sections),
                "regions_processed": list(set(s["region"] for s in silence_sections))
            })
            print("    ✅ Success")
        else:
            results.append({"file": file_path.name, "status": "failed", "error": "processing failed"})
            print("    ❌ Failed")
        
        print()
    
    # Save report
    if SAVE_REPORT:
        report = {
            "processing_date": datetime.now().isoformat(),
            "configuration": {
                "input_folder": INPUT_FOLDER,
                "output_folder": OUTPUT_FOLDER,
                "edge_duration": EDGE_DURATION,
                "edge_interval": EDGE_INTERVAL,
                "edge_threshold": EDGE_THRESHOLD,
                "middle_interval": MIDDLE_INTERVAL,
                "middle_threshold": MIDDLE_THRESHOLD,
                "trim_edges_only": TRIM_EDGES_ONLY,
                "safe_mode": SAFE_MODE
            },
            "results": results
        }
        
        report_path = output_path / "smart_trimming_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"Report saved: {report_path}")
    
    # Summary
    print("\n" + "=" * 50)
    print("PROCESSING COMPLETE")
    print("=" * 50)
    
    success_count = sum(1 for r in results if r["status"] == "success")
    failed_count = sum(1 for r in results if r["status"] == "failed")
    copied_count = sum(1 for r in results if r["status"] == "copied_original")
    copy_failed_count = sum(1 for r in results if r["status"] == "copy_failed")
    
    print(f"✅ Successfully trimmed: {success_count}")
    print(f"📁 Copied unchanged: {copied_count}")
    print(f"❌ Failed processing: {failed_count}")
    print(f"❌ Failed copying: {copy_failed_count}")
    
    total_output = success_count + copied_count
    print(f"\n📂 Total files in output folder: {total_output}")
    print(f"\nOutput folder: {OUTPUT_FOLDER}")
    
    if success_count > 0:
        total_original = sum(r.get("original_duration", 0) for r in results if r["status"] == "success")
        total_removed = sum(r.get("silence_removed", 0) for r in results if r["status"] == "success")
        if total_original > 0:
            print(f"Total time saved: {total_removed:.1f}s ({100*total_removed/total_original:.1f}%)")


if __name__ == "__main__":
    print("Smart Video Trimmer - Hardcoded Configuration")
    print("Edit the settings at the top of this file to customize behavior\n")
    
    try:
        process_videos()
    except KeyboardInterrupt:
        print("\n\nProcessing interrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()