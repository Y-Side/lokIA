import logging
from brain.prompt import Personality
from dotenv import load_dotenv
from google.api_core import exceptions
from PIL import Image
import logging
import google.generativeai as genai
import os
import time
import requests
import datetime

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class Interpreter:
  def __init__(self):
    logging.info("Interpreter class initialized")
    load_dotenv()
    self.personality=Personality()
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    self.flash_model = genai.GenerativeModel(
      model_name="gemini-3-flash-preview",
      system_instruction=self.personality.prompt
    )
    self.pro_model = genai.GenerativeModel(
      model_name="gemini-3.1-pro-preview",
      system_instruction=self.personality.prompt
    )
    self.chat_session = self.flash_model.start_chat(history=[])
    self.error_429_time= 0

  def _decide_model(self, user_input, has_image=False):
    logging.info("deciding wich model is the best for what you ask")
    key_words = ['analiza', 'optimiza', 'error', 'porque', 'por que', 'genera']
    if has_image:
      logging.info("Pro model selected")
      return self.pro_model
    
    user_input = user_input.lower()
    for word in key_words:
      if word in user_input:
        logging.info("Pro model selected")
        return self.pro_model

    logging.info("flash model selected")
    return self.flash_model

  def send_query(self, user_input, image_path):
    if (time.time() - self.error_429_time) < 900:
      logging.warning("Resources Timer is up.")
      yield f"Estoy durmiendo. Me despertare en {900 - (time.time() - self.error_429_time)} segundos"
      return
    try:
      clean_text = self.personality.clean_text(user_input)
      has_image = image_path is not None

      model = self._decide_model(clean_text, has_image)

      if has_image:
        if not os.path.exists(image_path):
          logging.info("The image path doesn't exist")
          content = clean_text
        else:
          logging.info("Image detected. Adding it into the query")
          img = Image.open(image_path)
          content = [clean_text, img]
      else:
        logging.info("No image detected. Sending clean text")
        content = clean_text

      self.chat_session = model.start_chat(history=self.chat_session.history)
      response = self.chat_session.send_message(content, stream=True)
      for chunk in response:
        yield chunk.text

    except exceptions.ResourceExhausted:
      logging.error("Error 429 detected. setting timer for 15 minutes")
      self.error_429_time = time.time()
      yield "Haz agotado los todos los tokens. Voy a dormir por 15 minutos"

    except Exception as e:
      logging.error(f"An error has ocurred. Error: {str(e)}")
      yield "Ha ocurrido un error mientras procesaba tu peticion" 

