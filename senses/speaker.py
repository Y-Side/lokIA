import subprocess
import os
import winsound
import logging

# Ensure logging is configured if executed standalone
if not logging.getLogger().hasHandlers():
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
    )

class Speaker:
    def __init__(self):
        logging.info("Initializing Speaker (Piper)...")
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.piper_exe = os.path.join(self.base_path, "piper_engine", "piper.exe")
        self.model_path = os.path.join(self.base_path, "voices", "es_MX-claude-high.onnx")
        self.output_wav = os.path.join(self.base_path, "temp_speech.wav")
        
        if not os.path.exists(self.piper_exe):
            logging.error(f"Piper executable not found at {self.piper_exe}")
        if not os.path.exists(self.model_path):
            logging.error(f"Voice model not found at {self.model_path}")
        
        logging.info("Speaker initialized.")

    def talk(self, text):
        logging.info(f"Jarvis speaking: '{text}'")
        if os.path.exists(self.output_wav):
            try: 
                os.remove(self.output_wav)
            except Exception as e:
                logging.warning(f"Could not remove existing temp wav: {e}")

        command = [
            self.piper_exe, 
            "--model", self.model_path, 
            "--output_file", self.output_wav
        ]
        
        try:
            logging.info("Running Piper engine...")
            process = subprocess.Popen(command, stdin=subprocess.PIPE, text=True, encoding='utf-8')
            process.communicate(input=text) 
            
            if os.path.exists(self.output_wav):
                logging.info("Playing audio...")
                winsound.PlaySound(self.output_wav, winsound.SND_FILENAME)
                
                try:
                    os.remove(self.output_wav)
                    logging.info("Temp audio file cleaned up.")
                except Exception as e:
                    logging.warning(f"No se pudo borrar el temporal: {e}")
            else:
                logging.error("Piper failed to generate output_wav file.")
        except Exception as e:
            logging.error(f"Error in Speaker.talk: {str(e)}", exc_info=True)
