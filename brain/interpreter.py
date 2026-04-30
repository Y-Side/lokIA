from prompt import Personality
from dotenv import load_dotenv
from google.api_core import exceptions
import google.generativeai as genai
import os
import time
import requests
import datetime
from PIL import pillow

class Interpreter:
  def __init__(self):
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

  def _decide_model(self, user_input, has_image=False):
    key_words = ['analiza', 'optimiza', 'error', 'porque', 'por que']
    if has_image:
      return self.pro_model
    
    user_input = user_input.lower()
    for word in key_words:
      if word in user_input:
        return self.pro_model

    return self.flash_model
