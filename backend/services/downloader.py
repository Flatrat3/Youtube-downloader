import os
import yt_dlp
import uuid

class DownloadService:
    def __init__(self, temp_dir="temp", ffmpeg_path=None):
        self.temp_dir = temp_dir
        self.ffmpeg_path = ffmpeg_path
        os.makedirs(self.temp_dir, exist_ok=True)

    def download(self, url: str, job_id: str) -> str:
        """
        Downloads a video from YouTube URL.
        Returns the absolute path to the downloaded file.
        """
        output_template = os.path.join(self.temp_dir, f"{job_id}_%(title)s.%(ext)s")
        
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': output_template,
            'quiet': True,
            'no_warnings': True,
            'ffmpeg_location': self.ffmpeg_path,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            },
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web'],
                },
            }
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                return os.path.abspath(filename)
        except Exception as e:
            print(f"Error downloading video: {e}")
            raise e
