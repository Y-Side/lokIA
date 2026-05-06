import logging
from brain.prompt import Personality
from config import config
from PIL import Image
from google import genai
from google.genai import types, errors
import os
import time
import requests
import datetime

if not logging.getLogger().hasHandlers():
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
    )

class Interpreter:
  def __init__(self):
    logging.info("Initializing Interpreter...")
    self.personality = Personality()
    api_key = config.GEMINI_API_KEY
    if not api_key:
      logging.error("GEMINI_API_KEY not found in config!")
    self.client = genai.Client(api_key=api_key)
    self.flash_model_id = "gemini-3-flash-preview"
    self.pro_model_id = "gemini-3.1-pro-preview"
    
    self.chat_session = self.client.chats.create(
      model=self.flash_model_id,
      config=types.GenerateContentConfig(
        system_instruction=self.personality.prompt
      )
    )
    self.error_429_time = 0
    logging.info("Interpreter class initialized successfully.")

  def _decide_model(self, user_input, has_image=False):
    logging.info(f"Deciding model for input: '{user_input[:50]}...' (Has image: {has_image})")    
    if has_image:
      logging.info("Visual input detected. Selecting Pro model.")
      return self.pro_model_id

    logging.info("Standard input detected. Selecting Flash model.")
    return self.flash_model_id

  def send_query(self, user_input, image_path=None):
    current_time = time.time()
    if (current_time - self.error_429_time) < 900:
      wait_time = int(900 - (current_time - self.error_429_time))
      logging.warning(f"Rate limit active. Waiting {wait_time} more seconds.")
      yield f"Estoy durmiendo. Me despertare en {wait_time} segundos"
      return

    try:
      logging.info("Preparing query...")
      clean_text = self.personality.clean_text(user_input)
      has_image = image_path is not None

      model_id = self._decide_model(clean_text, has_image)

      if has_image:
        if not os.path.exists(image_path):
          logging.warning(f"Image path '{image_path}' does not exist. Falling back to text only.")
          content = clean_text
        else:
          logging.info(f"Attaching image: {image_path}")
          img = Image.open(image_path)
          content = [clean_text, img]
      else:
        content = clean_text

      self.chat_session = self.client.chats.create(
          model=model_id,
          history=self.chat_session.get_history(),
          config=types.GenerateContentConfig(system_instruction=self.personality.prompt)
      )
      response = self.chat_session.send_message_stream(content)
      
      logging.info("Receiving stream chunks...")
      for chunk in response:
        yield chunk.text
      logging.info("Query processing complete.")

    except errors.APIError as e:
      if e.code == 429:
        logging.error("Resource exhausted (Error 429). Setting 15-minute cooldown.")
        self.error_429_time = time.time()
        yield "Haz agotado los todos los tokens. Voy a dormir por 15 minutos"
      elif e.code == 503:
        logging.error("Service unavailable (Error 503). The model is experiencing high demand.")
        yield "Lo siento, mis servidores están saturados ahora mismo por la alta demanda. Intenta de nuevo en un momento."
      else:
        logging.error(f"API Error in Interpreter.send_query: {str(e)}", exc_info=True)
        yield f"Ha ocurrido un error en la API: {str(e)}"

    except Exception as e:
      logging.error(f"Unexpected error in Interpreter.send_query: {str(e)}", exc_info=True)
      yield "Ha ocurrido un error mientras procesaba tu peticion" 

