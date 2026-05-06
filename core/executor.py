from core.actions import (
    open_path,
    open_app, 
    open_url, 
    close_app, 
    change_volume, 
    empty_recycle_bin, 
    change_brightness, 
    take_screenshot,
    manage_system_power,
    media_controls,
    fetch_system_resource_usage,
    write_text,
    click,
    execute_shortcut,
    system_info,
    move_file,
    list_dir,
    delete_file,
    get_file_info,
    create_folder,
    search_file,
    create_file,
    analyze_file,
    copy_file,
    get_web_content,
    scroll,
    search_video,
  )
import logging
import inspect

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - [%(filename)s] - %(message)s'
)

actions = {
  "open_app": open_app,
  "close_app": close_app,
  "search": open_url,
  "change_volume": change_volume,
  "empty_recycle_bin": empty_recycle_bin,
  "change_brightness": change_brightness,
  "take_screenshot": take_screenshot,
  "shortcut": execute_shortcut,
  "pc_info": system_info,
  "create_folder": create_folder,
  "get_file_info": get_file_info,
  "delete_file": delete_file,
  "list_directory": list_dir,
  "create_file": create_file,
  "click": click,
  "write": write_text,
  "move_file": move_file,
  "search_file": search_file,
  "read_file": analyze_file,
  "copy_file": copy_file,
  "website_analysis": get_web_content,
  "scroll": scroll,
  "search_video": search_video,
  "open_path": open_path,

  "power_off": lambda _: manage_system_power("s"),
  "restart": lambda _: manage_system_power("r"),
  "hibernate": lambda _:manage_system_power("h"),

  "next_track": lambda _:media_controls("next"),
  "previous_track": lambda _:media_controls("previous"),
  "pause_track": lambda _:media_controls("pause"),
  "play_track": lambda _:media_controls("play"),

  "ram_usage": lambda target: fetch_system_resource_usage({
      "sort_by": "memory_mb", 
      "limit": int(target) if str(target).isdigit() else 5
  }),
  "cpu_usage": lambda target: fetch_system_resource_usage({
      "sort_by": "cpu_usage_percent", 
      "limit": int(target) if str(target).isdigit() else 5
  }),

}

logging.info(f"Executor initialized with actions: {list(actions.keys())}")

def run_task(rawAction, rawTarget=""):
  action = rawAction.strip().lower()
  logging.info(f"Task Execution Started: action='{action}'")

  if isinstance(rawTarget, str):
    target = rawTarget.strip()
  else:
    target = rawTarget

  actionToDo = actions.get(action)

  if actionToDo:
    sig = inspect.signature(actionToDo)
    params = sig.parameters
    logging.info(f"Action '{action}' mapped to function. Parameters: {list(params.keys())}")
    
    try:
      if len(params) == 0:
        logging.info(f"Calling {action} with no parameters.")
        result = actionToDo()
      else:
        logging.info(f"Calling {action} with target: {target}")
        result = actionToDo(target)

      if not result:
        logging.warning(f"Action '{action}' returned None.")
        return {"status": "fail", "msg": "Action returned no result."}

      status = result.get("status")
      msg = result.get("msg", "No message provided")
      
      if status == "success":
        logging.info(f"SUCCESS: {msg}")
        if result.get('data'):
            logging.info(f"Result Data: {result.get('data')}")
        return result

      elif status == "partial":
        logging.warning(f"PARTIAL SUCCESS: {msg}")
        return result

      elif status == "fail":
        logging.error(f"FAILURE: {msg}")
        return result
    
    except Exception as e:
      logging.error(f"Execution error in action '{action}': {str(e)}", exc_info=True)
      return {"status": "fail", "msg": str(e)}

  else:
    logging.error(f"Action '{action}' not found in registered actions.")
    return {"status": "fail", "msg": f"No action named {action}"}

if __name__ == "__main__":
  run_task("search_file", {"filename": "Aquile Reader.exe"})


