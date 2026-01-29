import whisper
import os

class TranscribeService:
    def __init__(self, model_size="base"):
        print(f"Loading Whisper model: {model_size}...")
        self.model = whisper.load_model(model_size)
        print("Whisper model loaded.")

    def transcribe(self, audio_path: str):
        """
        Transcribes audio from the given path.
        Returns a list of segments with start, end, and text.
        """
        try:
            print(f"Transcribing {audio_path}...")
            result = self.model.transcribe(audio_path)
            print("Transcription complete.")
            return result["segments"]
        except Exception as e:
            print(f"Error extracting transcript: {e}")
            raise e

    def to_srt(self, segments: list) -> str:
        """
        Converts Whisper segments to SRT format string.
        """
        def format_timestamp(seconds: float):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            remaining_seconds = seconds % 60
            millis = int((remaining_seconds - int(remaining_seconds)) * 1000)
            return f"{hours:02}:{minutes:02}:{int(remaining_seconds):02},{millis:03}"

        srt_content = ""
        for i, segment in enumerate(segments, start=1):
            start = format_timestamp(segment["start"])
            end = format_timestamp(segment["end"])
            text = segment["text"].strip()
            srt_content += f"{i}\n{start} --> {end}\n{text}\n\n"
        
        return srt_content
