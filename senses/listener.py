import pyaudio
import vosk
import json
import os
import logging

# Ensure logging is configured if executed standalone
if not logging.getLogger().hasHandlers():
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
    )

class Listener:
  def __init__(self):
    logging.info("Initializing Listener (Vosk)...")
    self.base_path = os.path.dirname(os.path.abspath(__file__))
    self.model_path = os.path.join(self.base_path, 'vosk-model-es-0.42')
    
    if not os.path.exists(self.model_path):
      logging.error(f"Vosk model not found at {self.model_path}")
    
    self.model = vosk.Model(self.model_path)
    self.open_stream()
    logging.info("Listener initialized and ready.")
  
  def open_stream(self):
    logging.info("Opening PyAudio stream...")
    self.audioInstance = pyaudio.PyAudio()
    self.stream = self.audioInstance.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=16000,
        input=True,
        frames_per_buffer=2000
      )
    logging.info("Audio stream opened successfully.")

  def listen(self):
    audioDecodifier = vosk.KaldiRecognizer(self.model, 16000)
    logging.info("Listening for speech...")
    while True:
      try:
        data = self.stream.read(1000, exception_on_overflow=False)
        if audioDecodifier.AcceptWaveform(data):
          audioResult = json.loads(audioDecodifier.Result())
          text = audioResult.get('text')
          if text:
            logging.info(f"Speech recognized: '{text}'")
            return {"status": "success", "result": text}
      except Exception as e:
        logging.error(f"Error during audio listening: {str(e)}")
        return {"status": "fail", "result": ""}

  def close(self):
    logging.info("Closing Listener resources...")
    try:
      self.stream.stop_stream()
      self.stream.close()
      self.audioInstance.terminate()
      logging.info("Listener resources closed.")
    except Exception as e:
      logging.error(f"Error while closing Listener: {str(e)}")
