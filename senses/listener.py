import pyaudio
import vosk
import json
import os

class Listener:
  def __init__(self):
    self.base_path = os.path.dirname(os.path.abspath(__file__))
    self.model_path = os.path.join(self.base_path, 'vosk-model-es-0.42')
    self.model = vosk.Model(self.model_path)
    self.open_stream()
  
  def open_stream(self):
    self.audioInstance = pyaudio.PyAudio()
    self.stream = self.audioInstance.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=16000,
        input=True,
        frames_per_buffer=2000
      )

  def listen(self):
    audioDecodifier = vosk.KaldiRecognizer(self.model, 16000)
    while True:
      if audioDecodifier.AcceptWaveform(self.stream.read(1000, exception_on_overflow=False)):
        audioResult = json.loads(audioDecodifier.Result())

        if audioResult.get('text'):
          return {"status": "success", "result": audioResult.get("text")}

  def close(self):
    self.audioInstance.terminate()
    self.stream.stop_stream()
    self.stream.close()
