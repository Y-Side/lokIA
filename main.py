import json
import logging
import os
from brain.interpreter import Interpreter
from core.executor import run_task
from senses.listener import Listener
from senses.speaker import Speaker

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
)

def send_query_to_brain(lokia_voice=None, lokia_brain=None, query=None):
    logging.info("Sending query to brain...")
    full_response_text = "".join(list(lokia_brain.send_query(query)))
    
    try:
      logging.info("Attempting to parse AI response as JSON...")
      brain_response = json.loads(full_response_text)
    except json.JSONDecodeError:
      logging.error(f"Failed to parse AI response as JSON. Raw text: {full_response_text}")
      lokia_voice.talk("Lo siento, tuve un problema procesando esa respuesta. Intenta de nuevo.")
      return

    action = brain_response.get("action")
    action_details = brain_response.get("action_details")
    message = brain_response.get("message")
    task_compleated = brain_response.get("task_completed")

    if action and action != "null":
      max_step = 5
      steps = 0
      while not task_compleated:
        if steps >= max_step:
          logging.info(f"Max step reach. cancelling task...")
          break
        steps += 1
        logging.info(f"Action detected: '{action}' with details: {action_details}")
        task_result = run_task(action, action_details)
        if task_result.get("status") == "success" or task_result.get("status") == "partial":
          data_output = task_result.get("data")

          if data_output:
            logging.info("Re-injecting task results into the brain for final analysis...")
            system_input = f"SISTEMA: La acción se ejecutó con éxito. Aquí están los datos obtenidos: {data_output}. Ahora, responde al usuario basándote en esta información."            
          else:
            system_input = "SISTEMA: Acción completada con éxito pero no se generaron datos adicionales"

          final_response_gen = "".join(list(lokia_brain.send_query(system_input)))
            
          try:
            logging.info("Attempting to parse AI response as JSON...")
            brain_response = json.loads(final_response_gen)
          except json.JSONDecodeError:
            logging.error(f"Failed to parse AI response as JSON. Raw text: {final_response_gen}")
            break

          action = brain_response.get("action")
          action_details = brain_response.get("action_details")
          message = brain_response.get("message")
          task_compleated = brain_response.get("task_completed")

        if task_result and task_result.get("status") == "fail":
          logging.error(f"Action '{action}' failed: {task_result.get('msg')}")
          lokia_voice.talk("Falle a la hora de ejecutar la tarea. intenta de nuevo en un rato")
          continue
        else:
          logging.info(f"Action '{action}' executed successfully.")

    if message:
      logging.info(f"Jarvis response message: '{message}'")
      lokia_voice.talk(message)
    else:
      logging.warning("No message returned from AI.")


try:
  logging.info("--- Starting Jarvis System ---")
  logging.info("Initializing modules...")
  lokia_listener = Listener()
  lokia_voice = Speaker()
  lokia_brain = Interpreter()
  ai_name = "lokia"
  basepath = os.path.abspath(__file__)
  user_preferences_path = os.path.join(os.path.dirname(basepath), "utils", "user_preferences.json")
  data = {}
  if os.path.exists(user_preferences_path):
    with open(user_preferences_path, 'r', encoding='utf-8') as f:
      data = json.load(f)
  if data.get("agentName"):
    ai_name = data.get("agentName")
  
  logging.info("All modules initialized successfully.")

  lokia_voice.talk("que lo que hay para hoy?")

  while True:
    logging.info("Waiting for user voice input...")
    listen_data = lokia_listener.listen()
    listen_result = listen_data.get("result")
    
    if not listen_result: 
      logging.info("No voice input detected, continuing...")
      continue

    if "apágate" in listen_result.lower():
      logging.info("Shutdown keyword detected. Shutting down...")
      lokia_voice.talk("Tato entonces. Hablamos")
      break
    
    if ai_name.lower() in listen_result.lower():
      logging.info(f"User said: '{listen_result}'")
      send_query_to_brain(lokia_voice=lokia_voice, lokia_brain=lokia_brain, query=listen_result)
    

except Exception as e:
  logging.critical(f"Critical error in main loop: {str(e)}", exc_info=True)

finally:
  logging.info("Cleaning up and closing resources...")
  lokia_listener.close()
  logging.info("Jarvis System terminated.")
