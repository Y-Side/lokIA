import logging
import logging
from brain.interpreter import Interpreter
from core.executor import run_task
from senses.listener import Listener
from senses.speaker import Speaker

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

try:
  logging.info("Initializing modules")
  lokia_listener = Listener()
  lokia_voice = Speaker()
  lokia_brain = Interpreter()
  while True:
    logging.info("Listening what user wants to do...")
    listen_result = lokia_listener.listen().get("result")
    if listen_result.lower() == "apágate":
      logging.info("shutdown key word detected. shutting down.")
      lokia_voice.talk("Tato entonces. Hablamos")
      break

    if not listen_result: continue

    logging.info("sending query to brain...")
    brain_response = lokia_brain.send_query(listen_result)
    
    if brain_response.get("action"):
      logging.info("action detected. executing action")
      task_result = run_task(brain_response.get("action"), brain_response.get("action_details"))
      
      if task_result.get("status") == "fail":
        logging.info("action failed.")
        lokia_voice.talk("Falle a la hora de ejecutar la tarea. intenta de nuevo en un rato")
        continue

    lokia_voice.talk(brain_response.get("message"))

except Exception as e:
  logging.error(f"an error has ocurred. Error: {str(e)}")

finally:
  lokia_listener.close()
