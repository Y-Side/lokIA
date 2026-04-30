from yt_dlp.utils import system_identifier
from prompt import Personality
from dotenv import load_dotenv
import google.generativeai as genai
import os
import requests
import datetime


class Interpreter:
  def __init__(self):
    load_dotenv()
    self.personality=Personality()
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    self.flash_model = genai.GenerativeModel(
      model_name="gemini-2.5-flash",
      system_instruction=self.personality.prompt
    )
    self.pro_model = genai.GenerativeModel(
      model_name="gemini-2.5-pro",
      system_instruction=self.personality.prompt
    )
    self.chat_session = self.flash_model.start_chat(history=[])
