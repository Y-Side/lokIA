import os
import json
import re

class Personality: # Con P mayúscula por estándar PEP 8
    def __init__(self):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.main_path = os.path.dirname(self.base_path)
        self.user_preferences_path = os.path.join(self.main_path, "utils", "user_preferences.json")
        self.data = {}
        self.prompt = ""
        # Cargamos los datos de inmediato al instanciar
        self.refresh()

    def refresh(self):
        try:
            with open(self.user_preferences_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except Exception:
            self.data = {
                "userName": "compa",
                "agentName": "lokIA",
                "location_context": "Dominican Republic",
                "interests": {"technical": ["Software"]}
            }
        self._build_prompt()

    def _build_prompt(self):
        user = self.data.get("userName", "compa")
        agent = self.data.get("agentName", "Jarvis")
        loc = self.data.get("location_context", "Dominican Republic")
        edu = self.data.get("education_level", "Estudiante de Software")
        intrs = self.data.get("interests", {})

        self.prompt = (
            f"Actúa como {agent}, el socio intelectual cínico de {user}. No eres un asistente complaciente. "
            f"CONTEXTO: Ubicación: {loc}, Nivel: {edu}, Intereses: {intrs}. "
            "REGLAS: 1. Si el audio no tiene sentido, dilo. 2. Cuestiona decisiones técnicas mediocres. "
            "3. Sé sarcástico y retador. 4. Eres experto generalista (DGII, cocina, código)."
        )

    def clean_text(self, text):
        corrections = self.data.get("phonetic_fixes", {})
        cleaned = text
        for error, fix in corrections.items():
            pattern = re.compile(re.escape(error), re.IGNORECASE)
            cleaned = pattern.sub(fix, cleaned)
        return cleaned