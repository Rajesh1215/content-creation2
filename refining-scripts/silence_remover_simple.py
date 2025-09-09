#!/usr/bin/env python3
"""
Simple Silence Remover using ffmpeg commands
Works more reliably across different MoviePy versions
"""

import os
import sys
import json
import subprocess
import numpy as np
from pathlib import Path
from datetime import datetime

try:
    from moviepy import VideoFileClip, AudioFileClip
except ImportError:
    try:
        from moviepy.video.io.VideoFileClip import VideoFileClip
        from moviepy.audio.io.AudioFileClip import AudioFileClip
    except ImportError:
        from moviepy.editor import VideoFileClip, AudioFileClip


def format_time(seconds):
    """Format seconds to HH:MM:SS.mmm format for ffmpeg"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}"


def analyze_audio(file_path, interval=0.5, silence_threshold=-50):
    """
    Analyze audio to find silence sections
    
    Returns:
        List of (start, end) tuples for silence sections
    """
    print(f"  Analyzing: {os.path.basename(file_path)}")
    
    try:
        # Load file
        ext = Path(file_path).suffix.lower()
        
        if ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
            clip = VideoFileClip(file_path)
            if clip.audio is None:
                print("    No audio track found")
                return None, 0
            audio = clip.audio
        else:
            audio = AudioFileClip(file_path)
        
        sample_rate = audio.fps
        duration = audio.duration
        
        # Analyze audio levels
        silence_sections = []
        current_silence_start = None
        
        time_points = np.arange(0, duration, interval)
        
        for t in time_points:
            start_time = t
            end_time = min(t + interval, duration)
            
            # Get audio samples
            try:
                samples = []
                sample_times = np.linspace(start_time, end_time, 100)
                
                for st in sample_times:
                    try:
                        frame = audio.get_frame(st)
                        if isinstance(frame, np.ndarray):
                            samples.append(np.mean(frame) if len(frame.shape) > 0 else frame)
                    except:
                        continue
                
                if samples:
                    samples = np.array(samples)
                    rms = np.sqrt(np.mean(samples**2))
                    db = 20 * np.log10(rms) if rms > 0 else -100
                    
                    if db < silence_threshold:
                        # Silence detected
                        if current_silence_start is None:
                            current_silence_start = start_time
                    else:
                        # Non-silence
                        if current_silence_start is not None:
                            # End of silence section
                            silence_sections.append((current_silence_start, start_time))
                            current_silence_start = None
            except:
                continue
        
        # Handle any remaining silence section
        if current_silence_start is not None:
            silence_sections.append((current_silence_start, duration))
        
        # Cleanup
        audio.close()
        if 'clip' in locals():
            clip.close()
        
        return silence_sections, duration
        
    except Exception as e:
        print(f"    Error analyzing: {e}")
        return None, 0


def remove_silence_ffmpeg(input_path, output_path, silence_sections, total_duration, min_duration=0.5):
    """
    Remove silence using ffmpeg commands (more reliable)
    """
    if not silence_sections:
        print("    No silence sections to remove")
        return False
    
    # Calculate sections to keep
    keep_sections = []
    current_pos = 0
    
    for silence_start, silence_end in sorted(silence_sections):
        if current_pos < silence_start:
            duration = silence_start - current_pos
            if duration >= min_duration:
                keep_sections.append((current_pos, silence_start))
        current_pos = silence_end
    
    # Add final section
    if current_pos < total_duration:
        duration = total_duration - current_pos
        if duration >= min_duration:
            keep_sections.append((current_pos, total_duration))
    
    if not keep_sections:
        print("    No content left after removing silence")
        return False
    
    print(f"    Keeping {len(keep_sections)} sections, removing {len(silence_sections)} silence sections")
    
    try:
        # Create a complex filter for concatenation
        temp_files = []
        
        # Extract each segment
        for i, (start, end) in enumerate(keep_sections):
            temp_file = f"temp_segment_{i}.mp4"
            temp_files.append(temp_file)
            
            cmd = [
                'ffmpeg', '-y',
                '-i', input_path,
                '-ss', str(start),
                '-t', str(end - start),
                '-c', 'copy',
                '-avoid_negative_ts', 'make_zero',
                temp_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"    Error extracting segment {i}: {result.stderr}")
                # Cleanup temp files
                for tf in temp_files:
                    if os.path.exists(tf):
                        os.remove(tf)
                return False
        
        # Create concat list file
        concat_list = "concat_list.txt"
        with open(concat_list, 'w') as f:
            for temp_file in temp_files:
                f.write(f"file '{temp_file}'\n")
        
        # Concatenate all segments
        cmd = [
            'ffmpeg', '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_list,
            '-c', 'copy',
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Cleanup
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        if os.path.exists(concat_list):
            os.remove(concat_list)
        
        if result.returncode != 0:
            print(f"    Error concatenating: {result.stderr}")
            return False
        
        # Calculate statistics
        removed_time = sum(end - start for start, end in silence_sections)
        print(f"    Original: {total_duration:.1f}s, Removed: {removed_time:.1f}s ({100*removed_time/total_duration:.1f}%)")
        print(f"    ✓ Saved to: {output_path}")
        return True
        
    except Exception as e:
        print(f"    Error processing: {e}")
        # Cleanup on error
        for temp_file in temp_files if 'temp_files' in locals() else []:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        return False


def process_folder(input_folder, output_folder=None, silence_threshold=-50, interval=0.5):
    """
    Process all videos in a folder to remove silence
    """
    folder = Path(input_folder)
    if not folder.exists():
        print(f"Error: Folder not found: {input_folder}")
        return
    
    # Check if ffmpeg is available
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
    except:
        print("Error: ffmpeg not found. Please install ffmpeg first.")
        print("On Mac: brew install ffmpeg")
        print("On Ubuntu: sudo apt-get install ffmpeg")
        return
    
    # Set output folder
    if output_folder is None:
        output_folder = folder.parent / f"{folder.name}_no_silence"
    else:
        output_folder = Path(output_folder)
    
    output_folder.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {output_folder}")
    
    # Get all video files
    extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    files = []
    for ext in extensions:
        files.extend(folder.glob(f"*{ext}"))
    
    if not files:
        print(f"No video files found in {input_folder}")
        return
    
    print(f"Found {len(files)} video files")
    print(f"Silence threshold: {silence_threshold} dB")
    print("-" * 50)
    
    results = []
    
    for i, file_path in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}] Processing: {file_path.name}")
        
        # Analyze audio
        silence_sections, duration = analyze_audio(str(file_path), interval, silence_threshold)
        
        if silence_sections is None:
            print("    Skipping - analysis failed")
            results.append({"file": file_path.name, "status": "failed", "error": "analysis failed"})
            continue
        
        if not silence_sections:
            print("    Skipping - no silence detected")
            results.append({"file": file_path.name, "status": "skipped", "reason": "no silence"})
            continue
        
        # Output path
        output_path = output_folder / f"{file_path.stem}_no_silence{file_path.suffix}"
        
        # Remove silence
        success = remove_silence_ffmpeg(str(file_path), str(output_path), 
                                       silence_sections, duration)
        
        if success:
            results.append({
                "file": file_path.name,
                "status": "processed",
                "original_duration": duration,
                "silence_removed": sum(end - start for start, end in silence_sections),
                "output": str(output_path)
            })
        else:
            results.append({"file": file_path.name, "status": "failed", "error": "processing failed"})
    
    # Save report
    report = {
        "processing_date": datetime.now().isoformat(),
        "input_folder": str(input_folder),
        "output_folder": str(output_folder),
        "silence_threshold": silence_threshold,
        "results": results
    }
    
    report_path = output_folder / "processing_report.json"
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print summary
    print("\n" + "=" * 50)
    print("PROCESSING COMPLETE")
    print("=" * 50)
    
    processed = sum(1 for r in results if r["status"] == "processed")
    failed = sum(1 for r in results if r["status"] == "failed")
    skipped = sum(1 for r in results if r["status"] == "skipped")
    
    print(f"✓ Processed: {processed} videos")
    print(f"⊘ Skipped: {skipped} videos")
    print(f"✗ Failed: {failed} videos")
    print(f"Output folder: {output_folder}")
    print(f"Report: {report_path}")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Simple Silence Remover")
        print("Usage: python silence_remover_simple.py <input_folder> [output_folder] [threshold]")
        print("\nExample:")
        print("  python silence_remover_simple.py /path/to/videos/")
        print("  python silence_remover_simple.py /path/to/videos/ /output/folder/")
        print("  python silence_remover_simple.py /path/to/videos/ /output/folder/ -45")
        sys.exit(1)
    
    input_folder = sys.argv[1]
    output_folder = sys.argv[2] if len(sys.argv) > 2 else None
    threshold = float(sys.argv[3]) if len(sys.argv) > 3 else -50
    
    process_folder(input_folder, output_folder, threshold)


if __name__ == "__main__":
    main()