import ffmpeg
import os

class VideoService:
    def __init__(self, temp_dir="temp", ffmpeg_path=None):
        self.temp_dir = temp_dir
        self.ffmpeg_path = ffmpeg_path
        os.makedirs(self.temp_dir, exist_ok=True)

    def process_segment(self, video_path: str, start: float, end: float, job_id: str, subtitle_path: str = None) -> str:
        """
        Cuts the video segment and converts it to 9:16 vertical format using blur background.
        Optionally burns subtitles.
        Returns path to processed video.
        """
        output_path = os.path.join(self.temp_dir, f"{job_id}_final.mp4")
        
        try:
            # Input stream
            input_stream = ffmpeg.input(video_path, ss=start, t=end-start)
            
            # 1. Background layer: Scale to 1920 height, maintain aspect ratio, then crop 1080x1920 center, and blur
            background = (
                input_stream.video
                .filter('scale', w=-1, h=1920)
                .filter('crop', w=1080, h=1920)
                .filter('boxblur', luma_radius='20', luma_power='2')
            )
            
            # 2. Foreground layer: Scale to 1080 width, maintain aspect ratio
            foreground = (
                input_stream.video
                .filter('scale', 1080, -1)
            )
            
            # 3. Overlay foreground on background
            final_video = ffmpeg.overlay(background, foreground, x='(W-w)/2', y='(H-h)/2')
            
            # 4. Burn subtitles if provided
            if subtitle_path:
                # Note: Windows path escaping for ffmpeg filters can be tricky.
                # Usually standard slash is safer.
                subtitle_path_escaped = subtitle_path.replace("\\", "/").replace(":", "\\:")
                style = "Fontname=Arial,FontSize=24,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=3,Outline=2,Shadow=0,Alignment=2,MarginV=50"
                # Adjustment: Alignment 2 is bottom center. MarginV controls height.
                final_video = final_video.filter('subtitles', subtitle_path_escaped, force_style=style)

            # 5. Audio from input
            audio = input_stream.audio
            
            # Runner
            print("Running FFmpeg processing...")
            (
                ffmpeg
                .output(final_video, audio, output_path, vcodec='libx264', acodec='aac')
                .overwrite_output()
                .run(cmd=self.ffmpeg_path, quiet=True)
            )
            print(f"Video processed to {output_path}")
            return output_path
            
        except ffmpeg.Error as e:
            print(f"FFmpeg error: {e.stderr.decode('utf8') if e.stderr else str(e)}")
            raise e
