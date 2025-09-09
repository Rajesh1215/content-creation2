#!/usr/bin/env python3
"""
Batch Audio Analyzer - Analyzes all videos in a folder and exports metrics to JSON
"""

import sys
import os
import json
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


def analyze_single_file(file_path, interval=0.5):
    """
    Analyze a single video/audio file
    
    Returns:
        dict: Analysis results with sections categorized by audio level
    """
    result = {
        "file_name": os.path.basename(file_path),
        "file_path": str(file_path),
        "duration": 0,
        "sample_rate": 0,
        "interval": interval,
        "analysis_date": datetime.now().isoformat(),
        "sections": {
            "silence": [],  # < -50 dB
            "low": [],      # -50 to -40 dB
            "normal": [],   # -40 to -20 dB
            "loud": []      # > -20 dB
        },
        "statistics": {},
        "timeline": [],
        "error": None
    }
    
    try:
        # Load file
        ext = Path(file_path).suffix.lower()
        print(f"  Analyzing: {os.path.basename(file_path)}")
        
        if ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
            clip = VideoFileClip(file_path)
            if clip.audio is None:
                result["error"] = "No audio track in video"
                return result
            audio = clip.audio
        elif ext in ['.mp3', '.wav', '.m4a', '.aac', '.flac']:
            audio = AudioFileClip(file_path)
        else:
            result["error"] = f"Unsupported format: {ext}"
            return result
        
        # Get audio properties
        sample_rate = audio.fps
        duration = audio.duration
        
        result["duration"] = duration
        result["sample_rate"] = sample_rate
        
        # Analyze in intervals
        time_points = np.arange(0, duration, interval)
        
        all_db = []
        
        for t in time_points:
            start_time = t
            end_time = min(t + interval, duration)
            
            try:
                # Extract audio samples for this interval
                n_samples = int((end_time - start_time) * sample_rate)
                samples = []
                
                # Sample at regular intervals within the window
                sample_times = np.linspace(start_time, end_time, min(n_samples, 1000))
                for st in sample_times:
                    try:
                        frame = audio.get_frame(st)
                        if isinstance(frame, np.ndarray):
                            if len(frame.shape) > 0:
                                samples.append(np.mean(frame))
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
                
                all_db.append(db)
                
                # Create timeline entry
                timeline_entry = {
                    "start": round(start_time, 2),
                    "end": round(end_time, 2),
                    "start_formatted": format_time(start_time),
                    "end_formatted": format_time(end_time),
                    "rms": round(float(rms), 4),
                    "peak": round(float(peak), 4),
                    "db": round(float(db), 1)
                }
                
                # Categorize and add to appropriate section
                if db < -50:
                    category = "silence"
                elif db < -40:
                    category = "low"
                elif db < -20:
                    category = "normal"
                else:
                    category = "loud"
                
                timeline_entry["category"] = category
                result["timeline"].append(timeline_entry)
                
                # Add to sections (group consecutive sections)
                section_entry = {
                    "start": round(start_time, 2),
                    "end": round(end_time, 2),
                    "start_formatted": format_time(start_time),
                    "end_formatted": format_time(end_time),
                    "db": round(float(db), 1)
                }
                
                # Check if we can merge with the last entry in this category
                if result["sections"][category]:
                    last_entry = result["sections"][category][-1]
                    if abs(last_entry["end"] - start_time) < interval * 0.1:  # Consecutive
                        # Merge with previous entry
                        last_entry["end"] = round(end_time, 2)
                        last_entry["end_formatted"] = format_time(end_time)
                        last_entry["duration"] = round(last_entry["end"] - last_entry["start"], 2)
                        last_entry["avg_db"] = round((last_entry.get("avg_db", last_entry["db"]) + db) / 2, 1)
                    else:
                        section_entry["duration"] = round(end_time - start_time, 2)
                        section_entry["avg_db"] = round(float(db), 1)
                        result["sections"][category].append(section_entry)
                else:
                    section_entry["duration"] = round(end_time - start_time, 2)
                    section_entry["avg_db"] = round(float(db), 1)
                    result["sections"][category].append(section_entry)
                
            except Exception as e:
                continue
        
        # Calculate statistics
        if all_db:
            result["statistics"] = {
                "average_db": round(float(np.mean(all_db)), 1),
                "min_db": round(float(np.min(all_db)), 1),
                "max_db": round(float(np.max(all_db)), 1),
                "dynamic_range": round(float(np.max(all_db) - np.min(all_db)), 1),
                "total_segments": len(all_db),
                "silence_segments": sum(1 for db in all_db if db < -50),
                "low_segments": sum(1 for db in all_db if -50 <= db < -40),
                "normal_segments": sum(1 for db in all_db if -40 <= db < -20),
                "loud_segments": sum(1 for db in all_db if db >= -20)
            }
            
            # Calculate time in each category
            total_time = len(all_db) * interval
            result["statistics"]["time_distribution"] = {
                "silence": {
                    "seconds": round(result["statistics"]["silence_segments"] * interval, 2),
                    "percentage": round(100 * result["statistics"]["silence_segments"] / len(all_db), 1)
                },
                "low": {
                    "seconds": round(result["statistics"]["low_segments"] * interval, 2),
                    "percentage": round(100 * result["statistics"]["low_segments"] / len(all_db), 1)
                },
                "normal": {
                    "seconds": round(result["statistics"]["normal_segments"] * interval, 2),
                    "percentage": round(100 * result["statistics"]["normal_segments"] / len(all_db), 1)
                },
                "loud": {
                    "seconds": round(result["statistics"]["loud_segments"] * interval, 2),
                    "percentage": round(100 * result["statistics"]["loud_segments"] / len(all_db), 1)
                }
            }
        
        # Cleanup
        audio.close()
        if 'clip' in locals():
            clip.close()
        
        print(f"    ✓ Complete - Found {len(result['sections']['silence'])} silence, "
              f"{len(result['sections']['low'])} low, {len(result['sections']['normal'])} normal, "
              f"{len(result['sections']['loud'])} loud sections")
        
    except Exception as e:
        result["error"] = str(e)
        print(f"    ✗ Error: {e}")
    
    return result


def analyze_folder(folder_path, output_json="audio_analysis_results.json", interval=0.5):
    """
    Analyze all video/audio files in a folder
    
    Args:
        folder_path: Path to folder containing media files
        output_json: Output JSON file path
        interval: Analysis interval in seconds
    """
    # Get all video/audio files
    supported_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.mp3', '.wav', '.m4a', '.aac', '.flac']
    
    folder = Path(folder_path)
    if not folder.exists():
        print(f"Error: Folder not found: {folder_path}")
        return
    
    files = []
    for ext in supported_extensions:
        files.extend(folder.glob(f"*{ext}"))
        files.extend(folder.glob(f"*{ext.upper()}"))
    
    if not files:
        print(f"No supported media files found in {folder_path}")
        return
    
    print(f"Found {len(files)} media files to analyze")
    print(f"Analysis interval: {interval} seconds")
    print("-" * 50)
    
    # Analyze each file
    results = {
        "analysis_info": {
            "folder": str(folder_path),
            "total_files": len(files),
            "analysis_date": datetime.now().isoformat(),
            "interval": interval
        },
        "files": []
    }
    
    for i, file_path in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}] Processing: {file_path.name}")
        file_result = analyze_single_file(str(file_path), interval)
        results["files"].append(file_result)
    
    # Generate summary
    total_silence_time = sum(
        f["statistics"]["time_distribution"]["silence"]["seconds"] 
        for f in results["files"] 
        if f.get("statistics") and "time_distribution" in f["statistics"]
    )
    
    total_low_time = sum(
        f["statistics"]["time_distribution"]["low"]["seconds"] 
        for f in results["files"] 
        if f.get("statistics") and "time_distribution" in f["statistics"]
    )
    
    total_normal_time = sum(
        f["statistics"]["time_distribution"]["normal"]["seconds"] 
        for f in results["files"] 
        if f.get("statistics") and "time_distribution" in f["statistics"]
    )
    
    total_loud_time = sum(
        f["statistics"]["time_distribution"]["loud"]["seconds"] 
        for f in results["files"] 
        if f.get("statistics") and "time_distribution" in f["statistics"]
    )
    
    total_duration = sum(f["duration"] for f in results["files"] if f.get("duration"))
    
    results["summary"] = {
        "total_duration": round(total_duration, 2),
        "total_silence_time": round(total_silence_time, 2),
        "total_low_time": round(total_low_time, 2),
        "total_normal_time": round(total_normal_time, 2),
        "total_loud_time": round(total_loud_time, 2),
        "files_with_errors": sum(1 for f in results["files"] if f.get("error")),
        "files_analyzed": sum(1 for f in results["files"] if not f.get("error"))
    }
    
    # Save to JSON
    output_path = Path(output_json)
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n" + "=" * 50)
    print("ANALYSIS COMPLETE")
    print("=" * 50)
    print(f"Results saved to: {output_path.absolute()}")
    print(f"\nSummary:")
    print(f"  Files analyzed: {results['summary']['files_analyzed']}/{len(files)}")
    print(f"  Total duration: {results['summary']['total_duration']:.1f} seconds")
    print(f"  Silence time: {results['summary']['total_silence_time']:.1f} seconds")
    print(f"  Low audio time: {results['summary']['total_low_time']:.1f} seconds")
    print(f"  Normal audio time: {results['summary']['total_normal_time']:.1f} seconds")
    print(f"  Loud audio time: {results['summary']['total_loud_time']:.1f} seconds")
    
    # Create simplified summary JSON
    simplified_output = output_path.stem + "_simplified.json"
    simplified_results = {
        "folder": str(folder_path),
        "analysis_date": datetime.now().isoformat(),
        "files": []
    }
    
    for file_data in results["files"]:
        if file_data.get("error"):
            continue
            
        simplified_file = {
            "file": file_data["file_name"],
            "duration": file_data["duration"],
            "silence_sections": [],
            "low_sections": [],
            "normal_sections": [],
            "loud_sections": []
        }
        
        # Add section summaries
        for category in ["silence", "low", "normal", "loud"]:
            for section in file_data["sections"][category]:
                simplified_file[f"{category}_sections"].append({
                    "time": f"{section['start_formatted']} - {section['end_formatted']}",
                    "duration": section.get("duration", 0),
                    "avg_db": section.get("avg_db", section.get("db", 0))
                })
        
        simplified_results["files"].append(simplified_file)
    
    with open(simplified_output, 'w') as f:
        json.dump(simplified_results, f, indent=2)
    
    print(f"\nSimplified results saved to: {Path(simplified_output).absolute()}")


def remove_silence_from_video(video_path, silence_sections, output_path, 
                             include_low=False, min_keep_duration=0.5):
    """
    Remove silence sections from a video using ffmpeg for compatibility
    
    Args:
        video_path: Path to input video
        silence_sections: List of silence sections with start/end times
        output_path: Path for output video
        include_low: Also remove low audio sections
        min_keep_duration: Minimum duration of kept sections (avoid tiny clips)
    """
    import subprocess
    import tempfile
    
    try:
        print(f"  Loading video: {os.path.basename(video_path)}")
        
        # Get video duration using MoviePy
        clip = VideoFileClip(video_path)
        duration = clip.duration
        clip.close()
        
        # Build list of sections to keep (non-silence sections)
        sections_to_remove = []
        
        for section in silence_sections:
            sections_to_remove.append((section["start"], section["end"]))
        
        # Sort sections by start time
        sections_to_remove.sort(key=lambda x: x[0])
        
        # Merge overlapping or adjacent sections
        merged_remove = []
        for start, end in sections_to_remove:
            if merged_remove and start <= merged_remove[-1][1]:
                # Merge with previous section
                merged_remove[-1] = (merged_remove[-1][0], max(merged_remove[-1][1], end))
            else:
                merged_remove.append((start, end))
        
        # Calculate sections to keep
        sections_to_keep = []
        current_pos = 0
        
        for remove_start, remove_end in merged_remove:
            if current_pos < remove_start:
                keep_duration = remove_start - current_pos
                if keep_duration >= min_keep_duration:  # Only keep if long enough
                    sections_to_keep.append((current_pos, remove_start))
            current_pos = remove_end
        
        # Add final section if exists
        if current_pos < duration:
            keep_duration = duration - current_pos
            if keep_duration >= min_keep_duration:
                sections_to_keep.append((current_pos, duration))
        
        if not sections_to_keep:
            print("    ✗ No content left after removing silence")
            return False
        
        print(f"    Keeping {len(sections_to_keep)} sections, removing {len(merged_remove)} silence sections")
        
        # Use ffmpeg to extract and concatenate segments
        temp_dir = tempfile.mkdtemp()
        temp_files = []
        
        try:
            # Extract each segment using ffmpeg
            for i, (start, end) in enumerate(sections_to_keep):
                temp_file = os.path.join(temp_dir, f"segment_{i:04d}.mp4")
                temp_files.append(temp_file)
                
                # Use keyframe-accurate seeking to avoid black frames
                cmd = [
                    'ffmpeg', '-y', '-loglevel', 'error',
                    '-ss', str(start),  # Seek before input for faster processing
                    '-i', video_path,
                    '-t', str(end - start),
                    '-c:v', 'libx264',  # Re-encode video to avoid codec issues
                    '-c:a', 'aac',      # Re-encode audio
                    '-preset', 'fast',   # Fast encoding
                    '-crf', '18',       # High quality
                    '-avoid_negative_ts', 'make_zero',
                    '-pix_fmt', 'yuv420p',  # Ensure compatibility
                    temp_file
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    print(f"    Error extracting segment {i}: {result.stderr}")
                    raise Exception(f"Failed to extract segment {i}")
            
            # Create concat list file
            concat_list_path = os.path.join(temp_dir, "concat_list.txt")
            with open(concat_list_path, 'w') as f:
                for temp_file in temp_files:
                    f.write(f"file '{temp_file}'\n")
            
            # Concatenate all segments
            cmd = [
                'ffmpeg', '-y', '-loglevel', 'error',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_list_path,
                '-c', 'copy',
                output_path
            ]
            
            print(f"    Writing output video...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"    Error concatenating: {result.stderr}")
                raise Exception("Failed to concatenate segments")
            
            # Calculate stats
            original_duration = duration
            removed_duration = sum(end - start for start, end in merged_remove)
            new_duration = original_duration - removed_duration
            
            print(f"    Original: {original_duration:.1f}s, New: {new_duration:.1f}s, Removed: {removed_duration:.1f}s ({100*removed_duration/original_duration:.1f}%)")
            print(f"    ✓ Saved to: {output_path}")
            
            return True
            
        finally:
            # Cleanup temp files
            for temp_file in temp_files:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            if os.path.exists(concat_list_path):
                os.remove(concat_list_path)
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
        
    except subprocess.CalledProcessError as e:
        print(f"    ✗ ffmpeg not found. Please install ffmpeg:")
        print(f"      Mac: brew install ffmpeg")
        print(f"      Linux: sudo apt-get install ffmpeg")
        return False
    except Exception as e:
        print(f"    ✗ Error processing video: {e}")
        return False


def process_folder_remove_silence(folder_path, output_folder=None, 
                                 silence_threshold=-50, low_threshold=-40,
                                 remove_low=False, interval=0.5):
    """
    Process all videos in a folder to remove silence
    
    Args:
        folder_path: Input folder with videos
        output_folder: Output folder for processed videos (default: folder_path + "_no_silence")
        silence_threshold: dB threshold for silence
        low_threshold: dB threshold for low audio
        remove_low: Also remove low audio sections
        interval: Analysis interval
    """
    folder = Path(folder_path)
    if not folder.exists():
        print(f"Error: Folder not found: {folder_path}")
        return
    
    # Set output folder
    if output_folder is None:
        output_folder = Path(folder_path).parent / f"{folder.name}_no_silence"
    else:
        output_folder = Path(output_folder)
    
    # Create output folder
    output_folder.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {output_folder}")
    
    # First, analyze all videos
    print("\n" + "="*50)
    print("STEP 1: ANALYZING VIDEOS")
    print("="*50)
    
    supported_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    files = []
    for ext in supported_extensions:
        files.extend(folder.glob(f"*{ext}"))
        files.extend(folder.glob(f"*{ext.upper()}"))
    
    if not files:
        print(f"No video files found in {folder_path}")
        return
    
    print(f"Found {len(files)} video files")
    
    # Analyze each file
    analysis_results = []
    for i, file_path in enumerate(files, 1):
        print(f"\n[{i}/{len(files)}] Analyzing: {file_path.name}")
        result = analyze_single_file(str(file_path), interval)
        analysis_results.append(result)
    
    # Process videos to remove silence
    print("\n" + "="*50)
    print("STEP 2: REMOVING SILENCE FROM VIDEOS")
    print("="*50)
    
    processed_count = 0
    failed_count = 0
    
    for i, (file_path, analysis) in enumerate(zip(files, analysis_results), 1):
        if analysis.get("error"):
            print(f"\n[{i}/{len(files)}] Skipping {file_path.name} - Analysis error: {analysis['error']}")
            failed_count += 1
            continue
        
        # Collect sections to remove
        sections_to_remove = analysis["sections"]["silence"].copy()
        
        if remove_low:
            sections_to_remove.extend(analysis["sections"]["low"])
        
        if not sections_to_remove:
            print(f"\n[{i}/{len(files)}] Skipping {file_path.name} - No silence detected")
            continue
        
        print(f"\n[{i}/{len(files)}] Processing: {file_path.name}")
        
        # Create output path
        output_path = output_folder / f"{file_path.stem}_no_silence{file_path.suffix}"
        
        # Remove silence
        success = remove_silence_from_video(str(file_path), sections_to_remove, 
                                          str(output_path), include_low=remove_low)
        
        if success:
            processed_count += 1
        else:
            failed_count += 1
    
    # Save analysis report
    report_path = output_folder / "processing_report.json"
    report = {
        "processing_date": datetime.now().isoformat(),
        "input_folder": str(folder_path),
        "output_folder": str(output_folder),
        "total_files": len(files),
        "processed_files": processed_count,
        "failed_files": failed_count,
        "settings": {
            "silence_threshold": silence_threshold,
            "low_threshold": low_threshold,
            "remove_low": remove_low,
            "interval": interval
        },
        "file_results": []
    }
    
    for file_path, analysis in zip(files, analysis_results):
        if not analysis.get("error"):
            file_info = {
                "input_file": file_path.name,
                "output_file": f"{file_path.stem}_no_silence{file_path.suffix}",
                "original_duration": analysis["duration"],
                "silence_removed": sum(s.get("duration", 0) for s in analysis["sections"]["silence"]),
                "low_removed": sum(s.get("duration", 0) for s in analysis["sections"]["low"]) if remove_low else 0
            }
            report["file_results"].append(file_info)
    
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n" + "="*50)
    print("PROCESSING COMPLETE")
    print("="*50)
    print(f"✓ Processed: {processed_count} videos")
    print(f"✗ Failed: {failed_count} videos")
    print(f"Output folder: {output_folder}")
    print(f"Report saved: {report_path}")


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Batch Audio Analyzer and Silence Remover")
    parser.add_argument("action", choices=["analyze", "remove"], 
                       help="Action to perform: 'analyze' or 'remove'")
    parser.add_argument("folder", help="Input folder path")
    parser.add_argument("-o", "--output", help="Output path (JSON for analyze, folder for remove)")
    parser.add_argument("-i", "--interval", type=float, default=0.5, 
                       help="Analysis interval in seconds (default: 0.5)")
    parser.add_argument("--remove-low", action="store_true", 
                       help="Also remove low audio sections (for remove action)")
    parser.add_argument("--silence-threshold", type=float, default=-50,
                       help="Silence threshold in dB (default: -50)")
    parser.add_argument("--low-threshold", type=float, default=-40,
                       help="Low audio threshold in dB (default: -40)")
    
    args = parser.parse_args()
    
    if args.action == "analyze":
        output_json = args.output or "audio_analysis_results.json"
        analyze_folder(args.folder, output_json, args.interval)
    
    elif args.action == "remove":
        process_folder_remove_silence(
            args.folder, 
            args.output,
            silence_threshold=args.silence_threshold,
            low_threshold=args.low_threshold,
            remove_low=args.remove_low,
            interval=args.interval
        )


if __name__ == "__main__":
    main()