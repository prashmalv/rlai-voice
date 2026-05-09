from gtts import gTTS
import os

class TextToSpeechService:
    def __init__(self, language='en'):
        self.language = language

    def convert_text_to_speech(self, text, output_file='output.mp3'):
        tts = gTTS(text=text, lang=self.language, slow=False)
        tts.save(output_file)
        return output_file

    def play_audio(self, output_file):
        os.system(f"start {output_file}")  # For Windows
        # os.system(f"afplay {output_file}")  # For macOS
        # os.system(f"xdg-open {output_file}")  # For Linux

# Example usage:
# if __name__ == "__main__":
#     tts_service = TextToSpeechService()
#     tts_service.convert_text_to_speech("Hello, this is a text to speech conversion.", "hello.mp3")
#     tts_service.play_audio("hello.mp3")