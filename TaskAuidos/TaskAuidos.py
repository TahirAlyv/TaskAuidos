import os
import wave
from mutagen.mp3 import MP3 as MP3Meta
import pygame
import time
import json
 
class LogAudio:
    def __init__(self):
        self.logs = []
        self.audios = []

    def add_audio(self, audio):
        self.audios.append(audio)

    def log_action(self, action):
        self.logs.append(action)

    def save_to_file(self, filename="audio_stats.json"):
        data = {
            "logs": self.logs,
            "audios": [
                {
                    "filename": a.filename,
                    "type": a.type,
                    "duration": a.duration, 
                    "play_count": a.play_count,
                    "listened_time": a.listened_time
                }
                for a in self.audios
            ]
        }
        with open(filename, "w") as f:
            json.dump(data, f, indent=4)

    def show_statistics(self):
        if not self.audios:
            print("No audios found")
            return

        most_opened = max(self.audios, key=lambda a: a.play_count)
        most_listened = max(self.audios, key=lambda a: a.listened_time)

        print("\n--- Statistics ---")
        print(f"Most opened: {most_opened.filename} ({most_opened.play_count} times)")
        print(f"Most listened: {most_listened.filename} ({most_listened.listened_time} sec)")

    def load_from_file(self, filename="audio_stats.json"):
     try:
          with open(filename, "r") as f:
              data = json.load(f)    
        
          self.logs = data.get("logs", [])
          self.audios = []

          for a in data.get("audios", []):
              if a["type"] == "mp3":
                  audio_obj = MP3(a["filename"], a["duration"])
              elif a["type"] == "wav":
                  audio_obj = WAV(a["filename"], a["duration"])
              else:
                  audio_obj = Audio(a["filename"], a["duration"], a["type"])

              audio_obj.play_count = a.get("play_count", 0)
              audio_obj.listened_time = a.get("listened_time", 0)
              self.audios.append(audio_obj)

     except FileNotFoundError:
        pass




 
class Audio:
    def __init__(self, filename, duration, audiotype):
        self.filename = filename
        self.duration = duration
        self.play_count = 0
        self.listened_time = 0
        self.type = audiotype
        self.is_playing = False

    def play(self, seconds=None):
        seconds = seconds if seconds else self.duration
        print(f"Playing {self.filename} for {seconds} seconds")
        self.play_count += 1
        self.listened_time += seconds
        pygame.mixer.music.load(self.filename)
        pygame.mixer.music.play()
        self.is_playing = True
        time.sleep(seconds)
        self.stop()

    def stop(self):
        if self.is_playing:
            pygame.mixer.music.stop()
            self.is_playing = False
            print(f"Stopped {self.filename}")

class MP3(Audio):
    def __init__(self, filename, duration, bitrate=320):
        super().__init__(filename, duration, "mp3")
        self.bitrate = bitrate

    def play(self, seconds=None):
        print(f"MP3: {self.filename} is playing")
        super().play(seconds)

    def stop(self):
        print(f"MP3: {self.filename} stopped")
        super().stop()

class WAV(Audio):
    def __init__(self, filename, duration, sample_rate=44100):
        super().__init__(filename, duration, "wav")
        self.sample_rate = sample_rate

    def play(self, seconds=None):
        print(f"🎶 WAV: {self.filename} is playing")
        super().play(seconds)

    def stop(self):
        print(f"⏹️ WAV: {self.filename} stopped")
        super().stop()

 
pygame.mixer.init()

 

 
folder = "audios"
logger = LogAudio()

if os.path.exists("audio_stats.json"):
    logger.load_from_file()
else:
    folder = "audios"
    for file in os.listdir(folder):
        filepath = os.path.join(folder, file)
        if file.endswith(".mp3"):
            audio_meta = MP3Meta(filepath)
            duration = int(audio_meta.info.length)
            audio_obj = MP3(filepath, duration)
            logger.add_audio(audio_obj)
        elif file.endswith(".wav"):
            with wave.open(filepath, "rb") as wav_file:
                duration = int(wav_file.getnframes() / wav_file.getframerate())
                audio_obj = WAV(filepath, duration)
                logger.add_audio(audio_obj)

 
while True:
    choice = input("\nWhich type of audio do you want to see? (mp3/wav/all/exit): ").lower()
    if choice == "exit":
        print("Exiting...")
        break

    filtered_audios=[]

    if choice == "all":
        filtered_audios = logger.audios
    else:
        filtered_audios = [a for a in logger.audios if a.type == choice]

    filtered_audios = sorted(filtered_audios, key=lambda a: a.listened_time, reverse=True)

    if not filtered_audios:
        print(f"No {choice} files found!")
        continue

    for idx, audio in enumerate(filtered_audios):
        print(f"{idx + 1}. {audio.filename} ({audio.duration} sec)")

    sel = int(input(f"Select a file to play (1-{len(filtered_audios)}): "))
    if 1 <= sel <= len(filtered_audios):
        selected_audio = filtered_audios[sel - 1]
        seconds = input("How many seconds to play? (press Enter for full length): ")
        seconds = int(seconds) if seconds.strip() else None
        selected_audio.play(seconds)
        logger.log_action(f"Played {selected_audio.filename} for {seconds if seconds else selected_audio.duration} sec")
        logger.save_to_file()
    else:
        print("Invalid selection!")


logger.show_logs()
logger.show_statistics()
