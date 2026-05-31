"""
YouTube Shorts Generator - Modal.com Backend
This serverless function processes YouTube videos into 3 shorts with Hormozi-style captions.
"""

import modal
import os
import json
import tempfile
from pathlib import Path

# Create Modal app
app = modal.App("youtube-shorts-generator")

# Define the image with all required dependencies
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg", "git")
    .pip_install(
        "yt-dlp",
        "openai-whisper",
        "moviepy",
        "torch",
        "torchvision",
        "torchaudio",
        "numpy",
        "pillow",
        "boto3",  # For S3 and R2
        "google-cloud-storage",  # For GCS
    )
)

# Create a storage volume for temporary files
volume = modal.Volume.from_name("shorts-storage", create_if_missing=True)


@app.function(
    image=image,
    gpu="T4",  # GPU for Whisper transcription
    timeout=1800,  # 30 minutes timeout
    volumes={"/cache": volume},
    secrets=[modal.Secret.from_name("shorts-secrets")],  # Optional: for cloud storage
)
def process_video(youtube_url: str) -> dict:
    """
    Main processing function:
    1. Download YouTube video
    2. Transcribe with Whisper
    3. Split into 3 shorts
    4. Burn Hormozi-style captions
    5. Upload to temporary storage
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
        
        # Calculate split points (divide into roughly equal thirds)
        total_duration = video.duration
        split_duration = min(60, total_duration / 3)  # Max 60 seconds per short
        
        shorts_info = []
        
        for i in range(3):
            start_time = i * split_duration
            end_time = min((i + 1) * split_duration, total_duration)
            
            if end_time - start_time < 5:  # Skip if too short
                continue
            
            print(f"Processing Short {i+1}: {start_time:.1f}s - {end_time:.1f}s")
            
            # Extract clip
            clip = video.subclip(start_time, end_time)
            
            # Step 4: Get captions for this segment
            captions = get_captions_for_timerange(
                result['segments'], 
                start_time, 
                end_time
            )
            
            # Step 5: Burn Hormozi-style captions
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
            
            # Upload to temporary storage (using Modal's built-in file serving)
            # In production, upload to S3/R2/GCS
            video_url = upload_to_storage(output_path, f"short_{i+1}.mp4")
            
            shorts_info.append({
                "url": video_url,
                "title": f"Short {i+1} - {video_title}",
                "duration": int(end_time - start_time),
            })
            
            # Cleanup
            captioned_clip.close()
            clip.close()
        
        video.close()
        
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
        
        # Check if segment overlaps with our time range
        if seg_end >= start_time and seg_start <= end_time:
            # Adjust times relative to clip start
            captions.append({
                'start': max(0, seg_start - start_time),
                'end': min(end_time - start_time, seg_end - start_time),
                'text': segment['text'].strip(),
            })
    
    return captions


def add_hormozi_captions(clip, captions, offset=0):
    """
    Add Alex Hormozi-style captions:
    - UPPERCASE text
    - Bold, large font
    - Yellow/white colors with black outline
    - Positioned at bottom-center
    - Random emojis for engagement
    """
    from moviepy.editor import TextClip, CompositeVideoClip
    
    if not captions:
        return clip
    
    # Emoji pool for engagement
    emojis = ['💰', '🔥', '💪', '🚀', '⚡', '💯', '🎯', '📈', '✅', '🏆', '💡', '🎉']
    
    text_clips = []
    
    for caption in captions:
        # Hormozi style: UPPERCASE + occasional emoji
        text = caption['text'].upper()
        
        # Add emoji randomly (30% chance)
        if random.random() < 0.3:
            emoji = random.choice(emojis)
            text = f"{emoji} {text}"
        
        # Create text clip with Hormozi styling
        txt_clip = TextClip(
            text,
            fontsize=70,
            color='yellow',
            font='Arial-Bold',
            stroke_color='black',
            stroke_width=3,
            method='caption',
            size=(clip.w * 0.9, None),  # 90% of video width
        )
        
        # Position at bottom center (Hormozi style)
        txt_clip = txt_clip.set_position(('center', clip.h * 0.75))
        txt_clip = txt_clip.set_start(caption['start'])
        txt_clip = txt_clip.set_duration(caption['end'] - caption['start'])
        
        text_clips.append(txt_clip)
    
    # Composite video with captions
    final_clip = CompositeVideoClip([clip] + text_clips)
    
    return final_clip


def upload_to_storage(file_path: Path, filename: str) -> str:
    """
    Upload file to cloud storage and return public URL.
    Auto-detects provider based on environment variables.
    """
    import os
    
    # AWS S3
    if os.getenv('AWS_ACCESS_KEY_ID') and os.getenv('BUCKET_NAME'):
        import boto3
        
        s3 = boto3.client(
            's3',
            aws_access_key_id=os.environ['AWS_ACCESS_KEY_ID'],
            aws_secret_access_key=os.environ['AWS_SECRET_ACCESS_KEY'],
            region_name=os.environ.get('AWS_REGION', 'us-east-1')
        )
        
        bucket = os.environ['BUCKET_NAME']
        
        s3.upload_file(
            str(file_path),
            bucket,
            filename,
            ExtraArgs={
                'ContentType': 'video/mp4',
                'ACL': 'public-read'
            }
        )
        
        region = os.environ.get('AWS_REGION', 'us-east-1')
        if region == 'us-east-1':
            url = f'https://{bucket}.s3.amazonaws.com/{filename}'
        else:
            url = f'https://{bucket}.s3-{region}.amazonaws.com/{filename}'
        
        print(f"✅ Uploaded to S3: {url}")
        return url
    
    # Cloudflare R2
    elif os.getenv('R2_ACCESS_KEY_ID') and os.getenv('R2_BUCKET_NAME'):
        import boto3
        
        s3 = boto3.client(
            's3',
            endpoint_url=os.environ['R2_ENDPOINT'],
            aws_access_key_id=os.environ['R2_ACCESS_KEY_ID'],
            aws_secret_access_key=os.environ['R2_SECRET_ACCESS_KEY'],
        )
        
        bucket = os.environ['R2_BUCKET_NAME']
        s3.upload_file(str(file_path), bucket, filename, ExtraArgs={'ContentType': 'video/mp4'})
        
        public_url = os.environ['R2_PUBLIC_URL']
        url = f"{public_url}/{filename}"
        
        print(f"✅ Uploaded to R2: {url}")
        return url
    
    # Google Cloud Storage
    elif os.getenv('GCS_BUCKET_NAME'):
        from google.cloud import storage
        
        client = storage.Client()
        bucket = client.bucket(os.environ['GCS_BUCKET_NAME'])
        blob = bucket.blob(filename)
        blob.upload_from_filename(str(file_path), content_type='video/mp4')
        blob.make_public()
        
        url = blob.public_url
        print(f"✅ Uploaded to GCS: {url}")
        return url
    
    else:
        # No storage configured - return warning
        print(f"⚠️ WARNING: No cloud storage configured!")
        print(f"⚠️ Set AWS_ACCESS_KEY_ID, R2_ACCESS_KEY_ID, or GCS_BUCKET_NAME")
        print(f"⚠️ Video file saved at: {file_path}")
        
        # Return a placeholder URL - in production this will fail
        return f"https://storage-not-configured.example.com/{filename}"


@app.function(image=image)
@modal.web_endpoint(method="POST")
def web_process_video(data: dict):
    """
    Web endpoint that accepts POST requests with JSON:
    {
        "youtube_url": "https://www.youtube.com/watch?v=..."
    }
    """
    youtube_url = data.get("youtube_url")
    
    if not youtube_url:
        return {
            "success": False,
            "videos": [],
            "message": "No youtube_url provided",
        }
    
    # Process video asynchronously
    result = process_video.remote(youtube_url)
    
    return result


# For local testing
@app.local_entrypoint()
def main(url: str = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"):
    """Test the function locally"""
    result = process_video.remote(url)
    print(json.dumps(result, indent=2))


"""
DEPLOYMENT INSTRUCTIONS:

1. Install Modal CLI:
   pip install modal

2. Authenticate:
   modal token new

3. Deploy the app:
   modal deploy backend/modal_app.py

4. Get your endpoint URL:
   The deployment will output a URL like:
   https://your-username--youtube-shorts-generator-web-process-video.modal.run

5. Add this URL to your frontend .env file:
   VITE_API_ENDPOINT=https://your-endpoint.modal.run

6. (Optional) Set up cloud storage:
   - Create S3 bucket / R2 bucket / GCS bucket
   - Add credentials to Modal secrets:
     modal secret create shorts-secrets \
       AWS_ACCESS_KEY_ID=xxx \
       AWS_SECRET_ACCESS_KEY=yyy \
       BUCKET_NAME=zzz
   - Uncomment and implement the upload_to_storage() S3 code

7. Test the endpoint:
   curl -X POST https://your-endpoint.modal.run \
     -H "Content-Type: application/json" \
     -d '{"youtube_url": "https://www.youtube.com/watch?v=..."}'
"""
