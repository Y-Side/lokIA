import subprocess
import os
import winsound

class Speaker:
    def __init__(self):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.piper_exe = os.path.join(self.base_path, "piper_engine", "piper.exe")
        self.model_path = os.path.join(self.base_path, "voices", "es_MX-claude-high.onnx")
        self.output_wav = os.path.join(self.base_path, "temp_speech.wav")

    def talk(self, text):
        if os.path.exists(self.output_wav):
            try: os.remove(self.output_wav)
            except: pass 

        command = [
            self.piper_exe, 
            "--model", self.model_path, 
            "--output_file", self.output_wav
        ]
        
        process = subprocess.Popen(command, stdin=subprocess.PIPE, text=True, encoding='utf-8')
        process.communicate(input=text) 
        
        if os.path.exists(self.output_wav):
            winsound.PlaySound(self.output_wav, winsound.SND_FILENAME)
            
            try:
                os.remove(self.output_wav)
            except Exception as e:
                print(f"No se pudo borrar el temporal: {e}")
