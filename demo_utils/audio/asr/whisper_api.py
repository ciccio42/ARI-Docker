#!/usr/bin/python3.8
import numpy as np
import speech_recognition as sr
import openai
from speech_recognition import AudioData
from io import BytesIO
from threading import Thread
import time
import requests
from std_msgs.msg import String
from demo_utils.text_manager.textmanager import TextManagerSocial
import yaml
import random
import os
import rospkg


OPENAI_API_KEY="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"
TIMEOUT=5 
MAX_ATTEMPTS = 3 
   

class WhisperAPISpeechRecognition:
    '''WhisperAPISpeechRecognition implements SpeechRecognition through the use of the speech_recognition library.

    Transcribe an audio signal into text using the OpenAI Whisper API.
    This requires an OpenAI account for an API key.

    # Arguments
        sample_rate: float 
            Sampling rate
        sample_width: float 
            Size in bytes of each sample
        lang: str 
            Language ID string (speech_recognition)

    For more details refer to the speech_recognition library docs.
    '''

    def __init__(self, sample_rate, sample_width, lang): 
        self.sample_rate = sample_rate
        self.sample_width = sample_width
        self.lang = lang
        print("************lang: ", self.lang)
        openai.api_key=OPENAI_API_KEY
        self.TextManager = TextManagerSocial()

    def whisper_transcribe (self, audio_file, model, language: str):  
        
        if language.capitalize() == "Italian":
            language = "it"
        elif language.capitalize() == "English":
            language = "en"
        else:
            raise Exception(f"Language {language} not available")
        
        url = "https://api.openai.com/v1/audio/transcriptions"
        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",             
        }
        data = {
            "model": model,
            "language": language
        }
        files = {
            "file": audio_file,
        }

        attempts = 0
        while attempts <= MAX_ATTEMPTS:
            try:
                response = requests.post(url, headers=headers, data=data, files=files, timeout=TIMEOUT)
                #print(response.json())
                response.raise_for_status()  # Check for any error in the response
                return response.json()["text"]  # Success, exit the loop             
            except requests.exceptions.Timeout:
                attempts += 1
            except requests.exceptions.HTTPError:
                return ""
        print("Whisper requests failed")
        return ""
    
    def float2pcm(self, sig, dtype='int16'):
        """Convert floating point signal with a range from -1 to 1 to PCM.
        Any signal values outside the interval [-1.0, 1.0) are clipped.
        No dithering is used.
        Note that there are different possibilities for scaling floating
        point numbers to PCM numbers, this function implements just one of
        them.  For an overview of alternatives see
        http://blog.bjornroche.com/2009/12/int-float-int-its-jungle-out-there.html
        Parameters
        ----------
        sig : array_like
            Input array, must have floating point type.
        dtype : data type, optional
            Desired (integer) data type.
        Returns
        -------
        numpy.ndarray
            Integer data, scaled and clipped to the range of the given
            *dtype*.
        See Also
        --------
        pcm2float, dtype
        """
        sig = np.asarray(sig)
        if sig.dtype.kind != 'f':
            raise TypeError("'sig' must be a float array")
        dtype = np.dtype(dtype)
        if dtype.kind not in 'iu':
            raise TypeError("'dtype' must be an integer type")
        
        i = np.iinfo(dtype)
        
        abs_max = 2 ** (i.bits - 1)
       
        offset = i.min + abs_max
       
        return (sig * abs_max + offset).clip(i.min, i.max).astype(dtype)
        
    def transcribe(self, audio_data):
        # Convert in convinient object
        
        assert isinstance(audio_data, np.ndarray), type(audio_data)

        audio_data = self.float2pcm(audio_data, dtype=np.int16)
        #audio = AudioData(np.array(audio_data, dtype='int16').tobytes(), self.sample_rate, self.sample_width)
        audio = AudioData(audio_data.tobytes(), self.sample_rate, 2)
        
        # Transcribe
        try:
            start_time = time.time()
            wav_data = BytesIO(audio.get_wav_data())
            wav_data.name = "audio.wav"
            
            transcript= self.whisper_transcribe(wav_data,"whisper-1",self.lang)
            end_time = time.time()

            to_filter=["QTSS", "Amara.org","www.mesmerism.info"]
            for t in to_filter:
                if t in transcript: # per filtrare trascrizioni spurie di whisper
                    transcript=""
            return transcript
        except Exception as e:
            print(e)
            # Speech was unintelligible or the request failed
            response =""

        return response
    
    def stop(self):
        raise NotImplementedError