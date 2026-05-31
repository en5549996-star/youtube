"""
YouTube Shorts Generator - Hugging Face Spaces Alternative
FastAPI backend for deployment on Hugging Face Spaces with GPU
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
import tempfile
from pathlib import Path
import shutil

app = FastAPI(title="YouTube Shorts Generator")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your Vercel domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class VideoRequest(BaseModel):
    youtube_url: str


@app.get("/")
def root():
    return {
        "name": "YouTube Shorts Generator API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "POST /process-video": "Process YouTube video into 3 shorts"
        }
    }


@app.post("/process-video")
async def process_video_endpoint(request: VideoRequest):
    """
    Process YouTube video into 3 shorts with Hormozi-style captions
    """
    try:
        result = process_video(request.youtube_url)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def process_video(youtube_url: str) -> dict:
    """
    Main processing function
    """
    import yt_dlp
    import whisper
    from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
    import random
    
    print(f"📥 Starting processing for: {youtube_url}")
    
    # Create temp directory
    temp_dir = Path(tempfile.mkdtemp())
    
    try:
        # Step 1: Download YouTube video
        print("📥 Downloading video...")
        video_path = temp_dir / "input_video.mp4"
        
        ydl_opts = {
            'format': 'best[ext=mp4][height<=1080]',
            'outtmpl': str(video_path),
            'quiet': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            video_title = info.get('title', 'Video')
            duration = info.get('duration', 0)
        
        print(f"✅ Downloaded: {video_title} ({duration}s)")
        
        # Step 2: Transcribe with Whisper
        print("🎙️ Transcribing audio with Whisper...")
        model = whisper.load_model("base")
        result = model.transcribe(str(video_path), word_timestamps=True)
        
        print(f"✅ Transcribed {len(result['segments'])} segments")
        
        # Step 3: Split video into 3 parts
        print("✂️ Splitting video into 3 shorts...")
        video = VideoFileClip(str(video_path))
        
        total_duration = video.duration
        split_duration = min(60, total_duration / 3)
        
        shorts_info = []
        
        for i in range(3):
            start_time = i * split_duration
            end_time = min((i + 1) * split_duration, total_duration)
            
            if end_time - start_time < 5:
                continue
            
            print(f"Processing Short {i+1}: {start_time:.1f}s - {end_time:.1f}s")
            
            # Extract clip
            clip = video.subclip(start_time, end_time)
            
            # Get captions
            captions = get_captions_for_timerange(
                result['segments'], 
                start_time, 
                end_time
            )
            
            # Add Hormozi-style captions
            print(f"💬 Burning captions for Short {i+1}...")
            captioned_clip = add_hormozi_captions(clip, captions, start_time)
            
            # Export
            output_path = temp_dir / f"short_{i+1}.mp4"
            captioned_clip.write_videofile(
                str(output_path),
                codec='libx264',
                audio_codec='aac',
                fps=24,
                preset='medium',
                threads=4,
            )
            
            print(f"✅ Exported Short {i+1}")
            
            # For Hugging Face, save to static directory
            static_dir = Path("static/videos")
            static_dir.mkdir(parents=True, exist_ok=True)
            
            static_path = static_dir / f"short_{i+1}_{os.urandom(4).hex()}.mp4"
            shutil.copy(output_path, static_path)
            
            # Return URL relative to API
            video_url = f"/static/videos/{static_path.name}"
            
            shorts_info.append({
                "url": video_url,
                "title": f"Short {i+1} - {video_title}",
                "duration": int(end_time - start_time),
            })
            
            captioned_clip.close()
            clip.close()
        
        video.close()
        
        # Cleanup temp directory
        shutil.rmtree(temp_dir, ignore_errors=True)
        
        print(f"🎉 Processing complete! Generated {len(shorts_info)} shorts")
        
        return {
            "success": True,
            "videos": shorts_info,
            "message": f"Successfully generated {len(shorts_info)} shorts",
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Cleanup
        shutil.rmtree(temp_dir, ignore_errors=True)
        
        return {
            "success": False,
            "videos": [],
            "message": f"Error processing video: {str(e)}",
        }


def get_captions_for_timerange(segments, start_time, end_time):
    """Extract caption segments that fall within the time range"""
    captions = []
    
    for segment in segments:
        seg_start = segment['start']
        seg_end = segment['end']
        
        if seg_end >= start_time and seg_start <= end_time:
            captions.append({
                'start': max(0, seg_start - start_time),
                'end': min(end_time - start_time, seg_end - start_time),
                'text': segment['text'].strip(),
            })
    
    return captions


def add_hormozi_captions(clip, captions, offset=0):
    """Add Alex Hormozi-style captions"""
    from moviepy.editor import TextClip, CompositeVideoClip
    import random
    
    if not captions:
        return clip
    
    emojis = ['💰', '🔥', '💪', '🚀', '⚡', '💯', '🎯', '📈', '✅', '🏆', '💡', '🎉']
    
    text_clips = []
    
    for caption in captions:
        text = caption['text'].upper()
        
        if random.random() < 0.3:
            emoji = random.choice(emojis)
            text = f"{emoji} {text}"
        
        txt_clip = TextClip(
            text,
            fontsize=70,
            color='yellow',
            font='Arial-Bold',
            stroke_color='black',
            stroke_width=3,
            method='caption',
            size=(clip.w * 0.9, None),
        )
        
        txt_clip = txt_clip.set_position(('center', clip.h * 0.75))
        txt_clip = txt_clip.set_start(caption['start'])
        txt_clip = txt_clip.set_duration(caption['end'] - caption['start'])
        
        text_clips.append(txt_clip)
    
    final_clip = CompositeVideoClip([clip] + text_clips)
    
    return final_clip


# Serve static files
from fastapi.staticfiles import StaticFiles
os.makedirs("static/videos", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)
