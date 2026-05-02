import os
import json
from dotenv import load_dotenv

load_dotenv()

class config:
  GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")

  BASE_DIR = os.path.dirname(os.path.abspath(__file__))
  PREFS_PATH = os.path.join(BASE_DIR, "utils", "user_preferences.json")

  @classmethod
  def get_user_preferences_data(cls):
    try:
      with open(cls.PREFS_PATH, 'r', encoding='utf-8') as f:
        preference_data = json.load(f)
        data = {
          "agentName": preference_data.get("agentName", "loki"),
          "userName": preference_data.get("userName", "señor"),
          "location_context": preference_data.get("location_context", "Dominican Republic"),
          "education_level": preference_data.get("education_level", "Universitario"),
          "interests": preference_data.get("interests")
        }
        return data
    except Exception:
      return {
                "userName": "señor",
                "agentName": "loki",
                "location_context": "Dominican Republic",
                "education_level": "Universitario",
                "interests": {"Software", "cocina", "cine"}
              }
