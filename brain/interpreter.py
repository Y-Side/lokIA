import logging
from brain.prompt import Personality
from dotenv import load_dotenv
from google.api_core import exceptions
from PIL import Image
import google.generativeai as genai
import os
import time
import requests
import datetime

# Logging is configured in main.py, but we ensure basic config here for direct execution
if not logging.getLogger().hasHandlers():
    logging.basicConfig(
        level=logging.INFO, 
        format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
    )

class Interpreter:
  def __init__(self):
    logging.info("Initializing Interpreter...")
    load_dotenv()
    self.personality = Personality()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
      logging.error("GEMINI_API_KEY not found in environment variables!")
    genai.configure(api_key=api_key)

    self.flash_model = genai.GenerativeModel(
      model_name="gemini-3-flash-preview",
      system_instruction=self.personality.prompt
    )
    self.pro_model = genai.GenerativeModel(
      model_name="gemini-3.1-pro-preview",
      system_instruction=self.personality.prompt
    )
    self.chat_session = self.flash_model.start_chat(history=[])
    self.error_429_time = 0
    logging.info("Interpreter class initialized successfully.")

  def _decide_model(self, user_input, has_image=False):
    logging.info(f"Deciding model for input: '{user_input[:50]}...' (Has image: {has_image})")
    key_words = ['analiza', 'optimiza', 'error', 'porque', 'por que', 'genera']
    
    if has_image:
      logging.info("Visual input detected. Selecting Pro model.")
      return self.pro_model
    
    user_input_lower = user_input.lower()
    for word in key_words:
      if word in user_input_lower:
        logging.info(f"Keyword '{word}' detected. Selecting Pro model.")
        return self.pro_model

    logging.info("Standard input detected. Selecting Flash model.")
    return self.flash_model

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

      model = self._decide_model(clean_text, has_image)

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

      logging.info("Starting chat session and sending message...")
      self.chat_session = model.start_chat(history=self.chat_session.history)
      response = self.chat_session.send_message(content, stream=True)
      
      logging.info("Receiving stream chunks...")
      for chunk in response:
        yield chunk.text
      logging.info("Query processing complete.")

    except exceptions.ResourceExhausted:
      logging.error("Resource exhausted (Error 429). Setting 15-minute cooldown.")
      self.error_429_time = time.time()
      yield "Haz agotado los todos los tokens. Voy a dormir por 15 minutos"

    except Exception as e:
      logging.error(f"Unexpected error in Interpreter.send_query: {str(e)}", exc_info=True)
      yield "Ha ocurrido un error mientras procesaba tu peticion" 

