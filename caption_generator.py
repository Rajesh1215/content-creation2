#!/usr/bin/env python3
"""
Caption Generator - Extracts audio and generates word timestamps to JSON
"""

from moviepy.editor import VideoFileClip
import whisper
import json
import os
from typing import List, Dict, Optional

class CaptionGenerator:
    """
    Caption generator that extracts audio and creates word timestamps.
    """
    
    def __init__(self, whisper_model: str = "base"):
        """
        Initialize the caption generator.
        
        Args:
            whisper_model (str): Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.whisper_model_name = whisper_model
        
        # Load Whisper model
        print(f"🎤 Loading Whisper model: {whisper_model}")
        self.whisper_model = whisper.load_model(whisper_model)
        print("✅ Whisper model loaded successfully")
    
    def extract_audio(self, video_path: str, audio_path: str = "temp_audio.wav") -> bool:
        """
        Extract audio from video file.
        
        Args:
            video_path (str): Path to input video
            audio_path (str): Path for output audio
            
        Returns:
            bool: Success status
        """
        try:
            print(f"🎵 Extracting audio from: {video_path}")
            video = VideoFileClip(video_path)
            
            if video.audio is None:
                print("⚠️ Warning: Video has no audio track")
                video.close()
                return False
                
            video.audio.write_audiofile(audio_path, verbose=False, logger=None)
            video.close()
            print(f"✅ Audio extracted to: {audio_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error extracting audio: {e}")
            return False
    
    def generate_word_timestamps(self, audio_path: str) -> List[Dict]:
        """
        Generate word timestamps using Whisper.
        
        Args:
            audio_path (str): Path to audio file
            
        Returns:
            List[Dict]: List of word timestamp data
        """
        print("🎯 Transcribing audio with Whisper...")
        captions_data = self.whisper_model.transcribe(audio_path, word_timestamps=True)
        
        word_timestamps = []
        position_index = 0
        
        for segment in captions_data["segments"]:
            for word_data in segment.get("words", []):
                word_timestamps.append({
                    "word": word_data["word"].strip(),
                    "start": word_data["start"],
                    "end": word_data["end"],
                    "position": position_index,
                    "confidence": word_data.get("probability", 1.0)
                })
                position_index += 1
        
        print(f"✅ Generated {len(word_timestamps)} word timestamps")
        return word_timestamps
    
    def group_words_into_captions(self, word_timestamps: List[Dict], 
                                 max_words_per_caption: int = 8,
                                 max_caption_duration: float = 4.0) -> List[Dict]:
        """
        Group words into caption segments.
        
        Args:
            word_timestamps (List[Dict]): Word timestamp data
            max_words_per_caption (int): Maximum words per caption
            max_caption_duration (float): Maximum duration per caption
            
        Returns:
            List[Dict]: Caption segments with text and timing
        """
        if not word_timestamps:
            return []
        
        captions = []
        current_words = []
        caption_start = word_timestamps[0]["start"]
        
        for word_data in word_timestamps:
            current_words.append(word_data["word"])
            
            # Check if we should end current caption
            caption_duration = word_data["end"] - caption_start
            should_end = (
                len(current_words) >= max_words_per_caption or
                caption_duration >= max_caption_duration
            )
            
            if should_end:
                # Create caption
                caption_text = " ".join(current_words).strip()
                if caption_text:
                    captions.append({
                        "text": caption_text,
                        "start": caption_start,
                        "end": word_data["end"],
                        "duration": word_data["end"] - caption_start
                    })
                
                # Start new caption
                current_words = []
                caption_start = word_data["end"]
        
        # Handle remaining words
        if current_words:
            caption_text = " ".join(current_words).strip()
            if caption_text:
                captions.append({
                    "text": caption_text,
                    "start": caption_start,
                    "end": word_timestamps[-1]["end"],
                    "duration": word_timestamps[-1]["end"] - caption_start
                })
        
        print(f"✅ Created {len(captions)} caption segments")
        return captions
    
    def generate_captions_json(self, 
                              video_path: str,
                              output_json: str = "captions.json",
                              max_words_per_caption: int = 8,
                              max_caption_duration: float = 4.0,
                              include_word_timestamps: bool = True) -> Dict:
        """
        Generate captions and save to JSON file.
        
        Args:
            video_path (str): Path to input video
            output_json (str): Path for output JSON file
            max_words_per_caption (int): Maximum words per caption
            max_caption_duration (float): Maximum duration per caption
            include_word_timestamps (bool): Include individual word timestamps
            
        Returns:
            Dict: Caption data
        """
        # Create temp directory
        os.makedirs("temp", exist_ok=True)
        
        # Extract audio
        audio_path = "temp/temp_audio.wav"
        if not self.extract_audio(video_path, audio_path):
            raise Exception("Failed to extract audio from video")
        
        try:
            # Generate word timestamps
            word_timestamps = self.generate_word_timestamps(audio_path)
            
            # Group into captions
            captions = self.group_words_into_captions(
                word_timestamps, 
                max_words_per_caption,
                max_caption_duration
            )
            
            # Get video info
            video = VideoFileClip(video_path)
            video_info = {
                "duration": video.duration,
                "fps": video.fps,
                "size": video.size,
                "filename": os.path.basename(video_path)
            }
            video.close()
            
            # Create output data
            caption_data = {
                "video_info": video_info,
                "captions": captions,
                "total_captions": len(captions),
                "generation_settings": {
                    "max_words_per_caption": max_words_per_caption,
                    "max_caption_duration": max_caption_duration,
                    "whisper_model": self.whisper_model_name
                }
            }
            
            # Include word timestamps if requested
            if include_word_timestamps:
                caption_data["word_timestamps"] = word_timestamps
                caption_data["total_words"] = len(word_timestamps)
            
            # Save to JSON
            with open(output_json, 'w', encoding='utf-8') as f:
                json.dump(caption_data, f, indent=4, ensure_ascii=False)
            
            print(f"📄 Captions saved to JSON: {output_json}")
            print(f"   📊 Total captions: {len(captions)}")
            if include_word_timestamps:
                print(f"   📝 Total words: {len(word_timestamps)}")
            
            return caption_data
            
        finally:
            # Cleanup temp audio
            if os.path.exists(audio_path):
                os.remove(audio_path)


def main():
    """Test the caption generator."""
    
    print("🎬 Caption Generator")
    print("=" * 40)
    
    # Test video path
    video_path = "/Users/rajeshkammaluri/mine/content_creation2/input_vids/sometalk.mp4"
    
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file not found: {video_path}")
        print("Please make sure the video file exists at the specified path.")
        return
    
    # Initialize generator
    generator = CaptionGenerator(whisper_model="base")
    
    try:
        # Generate captions
        caption_data = generator.generate_captions_json(
            video_path=video_path,
            output_json="captions.json",
            max_words_per_caption=6,
            max_caption_duration=3.0,
            include_word_timestamps=True
        )
        
        print("\n🎉 Caption generation completed!")
        print(f"📁 Output files:")
        print(f"   - captions.json (caption data)")
        
        # Show preview of captions
        print(f"\n📋 Caption Preview (first 3):")
        for i, caption in enumerate(caption_data["captions"][:3]):
            print(f"   {i+1:2d}. [{caption['start']:.1f}s-{caption['end']:.1f}s] \"{caption['text']}\"")
        
        if len(caption_data["captions"]) > 3:
            print(f"   ... and {len(caption_data['captions']) - 3} more captions")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()