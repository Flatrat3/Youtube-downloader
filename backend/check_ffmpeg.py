
import imageio_ffmpeg
import os

exe_path = imageio_ffmpeg.get_ffmpeg_exe()
print(f"FFmpeg exe path: {exe_path}")
print(f"Directory: {os.path.dirname(exe_path)}")
if os.path.exists(os.path.dirname(exe_path)):
    print("Files in directory:")
    for f in os.listdir(os.path.dirname(exe_path)):
        print(f" - {f}")

# Check if we can run it
import subprocess
try:
    cmd = [exe_path, "-version"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    print("FFmpeg execution success:")
    print(result.stdout[:100])
except Exception as e:
    print(f"FFmpeg execution failed: {e}")
