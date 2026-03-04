import os
os.environ['AUDIODRIVER'] = 'pulse'
os.environ['PULSE_SERVER'] = 'unix:/run/user/1000/pulse/native'

import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

# Set Italian voice
voices = engine.getProperty('voices')
for voice in voices:
    print(voice.id)  # run this first to see available voices
    if 'it' in voice.id.lower():
        engine.setProperty('voice', voice.id)
        break

engine.say("Ciao capo, come stai?")
engine.runAndWait()

# import subprocess

# def say(text: str, rate: int = 150, volume: int = 200, lang: str = 'it'):
#     espeak = subprocess.Popen(
#         ['espeak-ng', '-v', lang, '-a', str(volume), '-s', str(rate), '--stdout', text],
#         stdout=subprocess.PIPE
#     )
#     paplay = subprocess.Popen(
#         ['paplay'],
#         stdin=espeak.stdout
#     )
#     espeak.stdout.close()
#     paplay.wait()

# if __name__ == "__main__":
#     say("Ciao capo, come stai?")