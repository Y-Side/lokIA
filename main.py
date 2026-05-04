import threading
import json
import logging
import threading
from config import config
from brain.interpreter import Interpreter
from core.executor import run_task
from senses.listener import Listener
from senses.speaker import Speaker
from frontend.gui import LokiGUI 

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
)

lokia_voice = None
lokia_brain = None
app = None # Placeholder global

def proccess_gui_command(text):
  threading.Thread(
      target=send_query_to_brain, 
      args=(lokia_voice, lokia_brain, text, app), 
      daemon=True
    ).start()

def send_query_to_brain(lokia_voice=None, lokia_brain=None, query=None, app=None):
    logging.info("Sending query to brain...")
    app.after(0, app.set_input_state, "disabled")
    app.after(0, app.terminal_msg, "Loki está pensando...")
    try:
        full_response_text = "".join(list(lokia_brain.send_query(query)))
        
        message = ""
        try:
          logging.info("Attempting to parse AI response as JSON...")
          brain_response = json.loads(full_response_text)
        except json.JSONDecodeError:
          logging.error(f"Failed to parse AI response as JSON. Raw text: {full_response_text}")
          message="Lo siento, tuve un problema procesando esa respuesta. Intenta de nuevo."
          app.after(0,app.terminal_msg, message)
          lokia_voice.talk(message)
          return

        action = brain_response.get("action")
        action_details = brain_response.get("action_details")
        message = brain_response.get("message")
        task_compleated = brain_response.get("task_completed")

        app.after(0,app.terminal_msg, message)

        if action and action != "null":
          max_step = 10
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

              if message:
                app.after(0, app.terminal_msg, message)

            if task_result and task_result.get("status") == "fail":
              logging.error(f"Action '{action}' failed: {task_result.get('msg')}")
              fail_msg = "Falle a la hora de ejecutar la tarea. intenta de nuevo en un rato"
              app.after(0, app.terminal_msg, fail_msg)
              lokia_voice.talk(fail_msg)
              continue
            else:
              logging.info(f"Action '{action}' executed successfully.")

        if message:
          logging.info(f"Jarvis response message: '{message}'")
          lokia_voice.talk(message)
        else:
          logging.warning("No message returned from AI.")
    finally:
        app.after(0, app.set_input_state, "normal")

def agent_system_init():
  try:
    logging.info("Initializing listener, voice and brain modules...")
    lokia_listener = Listener()

    user_prefs = config.get_user_preferences_data()
    ai_name = user_prefs.get("agentName", "loki")
    
    logging.info("All modules initialized successfully.")
    app.after(0, app.set_input_state, "normal")

    message = "que lo que hay para hoy?"
    app.after(0, app.terminal_msg, message)
    lokia_voice.talk(message)

    while True:
      logging.info("Waiting for user voice input...")
      listen_data = lokia_listener.listen()
      listen_result = listen_data.get("result")
      
      if not listen_result: 
        logging.info("No voice input detected, continuing...")
        continue
            
      if ai_name.lower() in listen_result.lower():
        app.after(0, app.terminal_msg, f"Usuario: {listen_result}")
      
        if "apágate" in listen_result.lower():
          logging.info("Shutdown keyword detected. Shutting down...")
          bye_msg = "Tato entonces. Hablamos"
          app.after(0, app.terminal_msg, bye_msg)
          lokia_voice.talk(bye_msg)
          break

        logging.info(f"User said: '{listen_result}'")
        send_query_to_brain(lokia_voice=lokia_voice, lokia_brain=lokia_brain, query=listen_result, app=app)
      

  except Exception as e:
    logging.critical(f"Critical error in main loop: {str(e)}", exc_info=True)

  finally:
    logging.info("Cleaning up and closing resources...")
    lokia_listener.close()
    logging.info("Jarvis System terminated.")

if __name__ == "__main__":
  logging.info("--- Starting Jarvis System ---")
  
  lokia_voice = Speaker()
  lokia_brain = Interpreter()
  app = LokiGUI(on_send_callback=proccess_gui_command)
  app.set_input_state("disabled")
  
  ai_thread = threading.Thread(target=agent_system_init, daemon=True)
  ai_thread.start()

  logging.info("Starting app...")
  app.mainloop()