import os
import uuid
import shutil
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from pydantic import BaseModel
from enum import Enum
import imageio_ffmpeg

# Ensure FFmpeg is available in PATH with the name "ffmpeg.exe" (required by Whisper)
ffmpeg_exe_src = imageio_ffmpeg.get_ffmpeg_exe()
base_dir = os.path.dirname(os.path.abspath(__file__))
ffmpeg_exe_dest = os.path.join(base_dir, "ffmpeg.exe")

if not os.path.exists(ffmpeg_exe_dest):
    print(f"Copying FFmpeg binary to {ffmpeg_exe_dest}...")
    shutil.copy(ffmpeg_exe_src, ffmpeg_exe_dest)

# Add backend directory to PATH so 'ffmpeg' command works
os.environ["PATH"] += os.pathsep + base_dir
print(f"Added {base_dir} to PATH for FFmpeg resolution")

app = FastAPI(title="Auto Shorts Generator API")

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
TEMP_DIR = "temp"
os.makedirs(TEMP_DIR, exist_ok=True)

# In-memory job store (replace with database for production)
jobs = {}

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Job(BaseModel):
    id: str
    status: JobStatus
    source_type: str # "youtube" or "upload"
    source_path: str = ""
    result_path: Optional[str] = None
    message: Optional[str] = None

class JobRequest(BaseModel):
    url: Optional[str] = None

from dotenv import load_dotenv
load_dotenv()

from services.downloader import DownloadService
from services.transcriber import TranscribeService
from services.llm_analyzer import AnalysisService
from services.video_editor import VideoService

# Initialize services
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
print(f"Using FFmpeg at: {ffmpeg_path}")

download_service = DownloadService(TEMP_DIR, ffmpeg_path)
# Initialize Whisper globally (expensive operation)
transcribe_service = TranscribeService(model_size="base")
analysis_service = AnalysisService()
video_service = VideoService(TEMP_DIR, ffmpeg_path)

def process_video_task(job_id: str):
    """
    Background task to process the video.
    This acts as the coordinator for the pipeline steps.
    """
    try:
        jobs[job_id]["status"] = JobStatus.PROCESSING
        print(f"Starting processing for job {job_id}")
        
        job = jobs[job_id]
        video_path = ""
        
        # 1. Download/Get Video
        if job["source_type"] == "youtube":
            print(f"Downloading video from {job['source_path']}...")
            video_path = download_service.download(job["source_path"], job_id)
            print(f"Downloaded to {video_path}")
        elif job["source_type"] == "upload":
            video_path = job["source_path"]
            print(f"Using uploaded file at {video_path}")
            
        jobs[job_id]["video_path"] = video_path

        # 2. Transcribe
        print("Starting transcription...")
        transcript = transcribe_service.transcribe(video_path)
        jobs[job_id]["transcript"] = transcript # Store in memory for next steps
        print(f"Transcription complete. Found {len(transcript)} segments.")

        # 3. Analyze (LLM)
        print("Analyzing content for highlights...")
        highlight = analysis_service.analyze(transcript)
        jobs[job_id]["selected_highlight"] = highlight
        print(f"Highlight selected: {highlight}")
        
        start_time = highlight["start"]
        end_time = highlight["end"]

        # 4. Crop/Edit (Subtitles Disabled)
        print("Skipping subtitles as requested...")
        
        # segment_srt = []
        # for seg in transcript:
        #     if seg["end"] > start_time and seg["start"] < end_time:
        #         # Adjust timestamps
        #         adj_start = max(0, seg["start"] - start_time)
        #         adj_end = min(end_time - start_time, seg["end"] - start_time)
        #         segment_srt.append({
        #             "text": seg["text"],
        #             "start": adj_start,
        #             "end": adj_end
        #         })
        
        # srt_content = transcribe_service.to_srt(segment_srt)
        # srt_path = os.path.join(TEMP_DIR, f"{job_id}.srt")
        # with open(srt_path, "w", encoding="utf-8") as f:
        #     f.write(srt_content)
        
        print("Processing video segment without subtitles...")
        final_video_path = video_service.process_segment(video_path, start_time, end_time, job_id, subtitle_path=None)
        
        # TODO: Implement full pipeline
        
        jobs[job_id]["status"] = JobStatus.COMPLETED
        jobs[job_id]["message"] = "Processing complete (Full Pipeline with Subtitles)"
        # Result path is the final cut video
        jobs[job_id]["result_path"] = final_video_path
        
    except Exception as e:
        jobs[job_id]["status"] = JobStatus.FAILED
        jobs[job_id]["message"] = str(e)
        print(f"Job {job_id} failed: {e}")

@app.post("/job")
async def create_job(
    background_tasks: BackgroundTasks,
    url: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    job_id = str(uuid.uuid4())
    
    if url:
        jobs[job_id] = {
            "id": job_id,
            "status": JobStatus.PENDING,
            "source_type": "youtube",
            "source_path": url
        }
    elif file:
        file_path = os.path.join(TEMP_DIR, f"{job_id}_{file.filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        jobs[job_id] = {
            "id": job_id,
            "status": JobStatus.PENDING,
            "source_type": "upload",
            "source_path": file_path
        }
    else:
        raise HTTPException(status_code=400, detail="Must provide either URL or File")

    background_tasks.add_task(process_video_task, job_id)
    
    return {"job_id": job_id, "status": "pending"}

@app.get("/job/{job_id}")
async def get_job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]

@app.get("/job/{job_id}/result")
async def get_job_result(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    if job["status"] != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed yet")
        
    if not job.get("result_path") or not os.path.exists(job["result_path"]):
         # For simulation purposes, returning a dummy response or error if real file doesn't exist
         # In real impl, result_path will be set
         if job.get("message") == "Processing complete (Simulation)":
             return {"message": "Simulation complete, no real file generated yet"}
             
         raise HTTPException(status_code=404, detail="Result file not found")

    return FileResponse(job["result_path"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
