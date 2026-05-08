from fnmatch import fnmatch
from urllib.parse import unquote
import logging
import pyautogui
import psutil
import subprocess
import webbrowser
import os
import json
import shutil
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc
import pyautogui
import datetime
import psutil
import time
import pyperclip
import pygetwindow as gw
import platform
import cpuinfo
from send2trash import send2trash
import fnmatch
import chardet
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright 
import logging
import yt_dlp

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

"""
                      ACTIONS RESUMEN
      1. RESTART ✅
      2. SHUTDOWN ✅
      3. SLEEP ✅
      4. AUDIO CONTROL ✅
      5. EMPTY RECYCLE BIN ✅
      6. SCREENSHOT ✅
      7. BRIGHTNESS CONTROL ✅
      8. NEXT MUSIC ✅
      9. PREVIOUS MUSIC ✅
      10. PAUSE MUSIC ✅
      11. TASK MANAGER ✅
      12. WRITE TEXT ✅
      13. KEYBOARD SHORTCUTS ✅
      14. CLICK ✅
      15. ORGANIZE FILES ✅
      16. SEARCH FILE ✅
      17. PC INFORMATION ✅
      18. OPEN APP ✅
      19. CLOSE APP ✅
      20. OPEN URL ✅
      21. Analyze Files ✅
      22. Website analysis ✅
      23. Search Youtube video ✅
      24. Youtube video analysis

"""
#=============== support functions ===============
def check_if_prohibited_path(file_path=None, dest_path=None):
  blacklist = ["*\\appData\\*", "*\\windows\\*", "*\\system32\\*", "*\\.git\\*", "*\\node_modules\\*", "*\\venv\\*","*\\program files\\*", "*\\program files (x86)\\*", "*\\*.json"]

  if file_path or dest_path:
    for path_prohibited in blacklist:
      if file_path and fnmatch.fnmatch(file_path.lower(), path_prohibited):
        return True
      if dest_path and fnmatch.fnmatch(dest_path.lower(), path_prohibited):
        return True
  return False


#=============== windows logic =============== 
def execute_command(command):
    logging.info(f"Executing command: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)

        if result.returncode == 0:
            return {"status": "success", "output": result.stdout}
        else:
            return {"status": "fail", "output": result.stderr}

    except Exception as e:
        return {"status": "fail", "output": str(e)}

def manage_system_power(state):
  logging.info(f"Managing system power. State: {state}")
  command = f"shutdown /{state} /f { '/t 0' if state != 'h' else ''}"
  result = execute_command(command)

  if result.get("status") == "success":
    if state == "s":
      return {"status": "success", "msg": "Shutting down..."}
    elif state == "r":
      return {"status": "success", "msg": "restarting..."}
    elif state == "h":
      return {"status": "success", "msg": "Hibernating..."}
  else:
    return {"status": "fail", "msg": f"i couldn't shutdown. {result.get('output')}"}
  
def empty_recycle_bin():
  logging.info("Emptying recycle bin...")
  command = "powershell.exe -Command Clear-RecycleBin -Force -Confirm:$false; exit 0"
  result = execute_command(command)

  if result.get("status") == "success":
    return {"status": "success", "msg": "The recycle bin is empty now"}

  elif result.get("status") == "fail":
    return {"status": "fail", "msg": f"I couldn't empty the recycle bin, it seems there's a file blocking me {result.get('output')}"}

def change_volume(rawLvl):
  logging.info(f"Changing volume to: {rawLvl}")
  try:
    lvl = float(rawLvl)
    if lvl < 0:
      lvl = 0
    elif lvl > 1 and lvl <= 100:
      lvl /= 100

  except Exception as e:
    return {"status": "fail", "msg": f"Error: {e}"}

  try:
    devices = AudioUtilities.GetSpeakers()
    interface = devices._dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))

    volume.SetMasterVolumeLevelScalar(lvl, None)

    current_volume = volume.GetMasterVolumeLevelScalar()
    return {"status": "success", "msg": f"The new volume level is {round((current_volume * 100), 2)}"}
  except Exception as e:
    return {"status": "fail", "msg": f"Cannot change the volume level. Errpr: {str(e)}"}

def change_brightness(rawLvl):
  logging.info(f"Changing brightness to: {rawLvl}")
  try:
    lvl = int(rawLvl)
    if lvl > 100:
      lvl = 100
    elif lvl < 0:
      lvl = 0
  except Exception as e:
    return {"status": "fail", "msg": f"There was an error while changing the brightness.\nError: {e}"}

  sbc.set_brightness(lvl)

  current_brightness = sbc.get_brightness()
  return {"status": "success", "msg": f"The brightness is set to {current_brightness}"}

def take_screenshot(data):
  logging.info("Taking screenshot...")
  if isinstance(data, str):
    filepath = data
  else:
    filepath = data.get("path") if data else None
  
  if not filepath:
    filepath = "last_screenshot.png"
  try:
    abs_path = os.path.abspath(filepath)
    pyautogui.screenshot(abs_path)
    return {"status": "success", "msg": f"Screenshot taken as {abs_path}", 'data': {'path': abs_path}}
  except Exception as e:
    logging.error(f"An error has ocurred while taking screenshot. Error: {str(e)}")
    return {"status": "fail", "msg": e}

def media_controls(action):
  logging.info(f"Executing media control: {action}")
  command = {
    "next": "nexttrack",
    "previous": "prevtrack",
    "play": "playpause",
    "pause": "playpause"
  }
  key = command.get(action.lower())

  if key:
    pyautogui.press(key)
    return {"status": "success", "msg": f"{action} action executed successfully"}
  else:
    return {"status": "fail", "msg": "I don't recognize that media command."}

def fetch_system_resource_usage(data):
  logging.info("Fetching system resource usage...")
  dt = data.get("delta_time") or 1
  limit = data.get("limit") or 5
  sort_by = data.get("sort_by") if data.get("sort_by") in ['memory_mb', 'cpu_usage_percent'] else 'memory_mb'

  disk_status1 = psutil.disk_io_counters() 
  io_data1 = psutil.net_io_counters()

  procs = list(psutil.process_iter(['pid', 'name', 'memory_info']))
  if sort_by == 'cpu_usage_percent':
    for p in procs:
        try:
          p.cpu_percent()
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
          pass

  cpu_usage = psutil.cpu_percent(interval=dt)

  io_data2 = psutil.net_io_counters()
  disk_status2 = psutil.disk_io_counters() 
    
  cpu_mhz = psutil.cpu_freq().current
  memory_status = psutil.virtual_memory()

  totalRam = round(memory_status.total / (1024 ** 3) ,2)
  availableRam = round(memory_status.available / (1024 ** 3), 2)
  usedRam = round(memory_status.used / (1024 ** 3), 2)
  usagePercent = memory_status.percent

  readSpeed = round(((disk_status2.read_bytes - disk_status1.read_bytes) / dt) / (1024 ** 2) ,2)
  writeSpeed = round(((disk_status2.write_bytes - disk_status1.write_bytes) / dt) / (1024 ** 2), 2)

  downloadVelo = round(((io_data2.bytes_recv - io_data1.bytes_recv) / dt) / 1024, 2)
  uploadVelo = round(((io_data2.bytes_sent - io_data1.bytes_sent) / dt) / 1024, 2)

  processess = []
  jarvis_pid = os.getpid()
  system_whitelist = ["System Idle Process", "System", "svchost.exe", "explorer.exe", "dwm.exe", "conhost.exe"]

  for proc in procs:
    try:
      if proc.info['pid'] == jarvis_pid or proc.info['pid'] in [0, 4]:
        continue
      if proc.info['name'].lower() in [n.lower() for n in system_whitelist]:
        continue

      cpu_p = proc.cpu_percent() if sort_by == 'cpu_usage_percent' else 0.0
            
      processess.append({
                          'pid': proc.info['pid'],
                          'name': proc.info['name'],
                          'memory_mb': round(proc.info['memory_info'].rss / (1024 ** 2), 2),
                          'cpu_usage_percent': cpu_p / psutil.cpu_count()
                          })

    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
      pass
    
  result = {
            "cpu_usage": cpu_usage,
            "cpu_frequency": round(cpu_mhz / 1000, 2),
            "total_ram": totalRam,
            "available_ram": availableRam,
            "used_ram": usedRam,
            "ram_percent": usagePercent,
            "disk_read_velocity": readSpeed,
            "disk_write_velocity": writeSpeed,
            "download_velo": downloadVelo,
            "upload_velo": uploadVelo,
            "top_consumers": sorted(processess, key=lambda x: x[sort_by], reverse=True)[:limit]
    }

  status = "success"
  message = "System monitoring active." 

  return {"status": status, "msg": message, "data": result}

def wait_for_window(title, timeout=10):
  logging.info(f"Waiting for window: {title}")
  start_time = time.time()
  while time.time() - start_time < timeout:
    windows = gw.getWindowsWithTitle(title)
    if windows:
      return windows[0]
    time.sleep(0.5)
  return None

def write_text(data):
  logging.info("Writing text...")
  text = data.get("text")
  window_title = data.get("window_title") or ""
  interval = data.get("interval") or 0.1
  press_enter = data.get("press_enter") or False

  if not text: return {"status": "fail", "msg": "The text cannot be empty"}

  try:
    if window_title != "":
      windows = gw.getWindowsWithTitle(window_title)
      if windows:
        target_window = windows[0]

      else:
        open_app_status = open_app(window_title)
        
        if open_app_status.get("status") == "success": 
          target_window = wait_for_window(window_title)
          if not target_window: return {"status": "fail", "msg": f"Timeout: {window_title} never appeared"}
        else:
          return {"status": "fail", "msg": f"There's no window name {window_title}"}
        
      target_window.activate()
      time.sleep(1)
      pyautogui.write(text, interval)
    else:
      time.sleep(2)
      pyperclip.copy(text)
      pyautogui.hotkey("ctrl", "v")
    
    if press_enter:
      pyautogui.press("enter")

  except Exception as e:
    return {"status": "fail", "msg": f"I cannot write that.\nError: {e}"}

  return {"status": "success", "msg": f"The text has been writen on {'the current window' if window_title == '' else window_title}"}

def execute_shortcut(action):
  logging.info(f"Executing shortcut: {action}")
  shortcuts = {
        # --- Básicos ---
    "copy": ["ctrl", "c"],
    "cut": ["ctrl", "x"],
    "paste": ["ctrl", "v"],
    "save": ["ctrl", "s"],
    "undo": ["ctrl", "z"],
    "redo": ["ctrl", "y"],
    "select_all": ["ctrl", "a"],
    "search": ["ctrl", "f"],
    
    # --- Ventanas y Navegación ---
    "close_window": ["alt", "f4"],
    "close_tab": ["ctrl", "f4"],     
    "switch_app": ["alt", "tab"],     
    "minimize_all": ["win", "d"],    
    "switch_tab": ["ctrl", "tab"],
    "fullscreen": ["f11"],
    
    # --- Sistema ---
    "lock_pc": ["win", "l"],
    "screenshot": ["win", "shift", "s"],
    "task_manager": ["ctrl", "shift", "esc"],
    "emoji_panel": ["win", "."],
    
    # --- Utilidades ---
    "help": ["f1"],
    "rename": ["f2"],
    "refresh": ["f5"],
    "dev_tools": ["f12"],
    "next_field": ["tab"],
    "previous_field": ["shift", "tab"],
    "zoom_in": ["ctrl", "plus"],
    "zoom_out": ["ctrl", "minus"]
  }
  try:
    if action in shortcuts:
      keys = shortcuts[action]
      pyautogui.hotkey(*keys)

      return {"status": "success", "msg": f"Shortcut {action} executed."}

    else:
      keys = [k.strip() for k in action.split("+")]
      pyautogui.hotkey(*keys)

      return {"status": "success", "msg": f"Custom shortcut {action} executed."}
 
  except Exception as e:
    return {"status": "fail", "msg": f"Failed to execute the shortcut.\nError: {e}"}

def click(data):
  logging.info("Executing click...")
  rawX = data.get("x")
  rawY = data.get("y")
  rawClickAmount = data.get("clickAmount")
  button = data.get("button")

  try:
    x_coord = float(rawX)
    y_coord = float(rawY)
    clickAmount = int(rawClickAmount)
  except:
    return {"status": "fail","msg":"Error while parsing the coords to number"}

  validButtons = ['left','right','middle']
  targetButton = button.strip().lower() if isinstance(button, str) else 'left'

  if targetButton not in validButtons:
    return {"status": "fail", "msg": f"{targetButton} is not a valid button. Use left, right or middle"}

  try:
    pyautogui.click(x=x_coord, y=y_coord, clicks=clickAmount, interval=0.3, button=targetButton, duration=0.1)
    return {"status": "success", "msg": f"Clicked {targetButton} at ({x_coord}, {y_coord})"}

  except Exception as e:
    return f"Error while clicking.\nError: {e}"

def scroll(rawTicks):
  logging.info(f"Executing scroll. Ticks: {rawTicks}")
  if rawTicks == None:
    return {"status": "fail", "msg": "Cannot perform a scroll whitout the number of ticks"}
  
  try:
    ticks = int(rawTicks)
  except ValueError:
    return {"status": "fail", "msg": f"{rawTicks} is not a valid number"}
  except Exception as e:
    return {"status": "fail", "msg": f"An error has ocurred while doing the scroll {str(e)}"}
  
  try:
    pyautogui.scroll(ticks)
    return {"status": "success", "msg": "Scroll completed"}

  except Exception as e:
    return {"status": "fail", "msg": f"An error has ocurred while doing the scroll. Error: {str(e)}"}

def system_info():
  logging.info("Gathering system info...")
  try:
    os = platform.system()
    osVersion = platform.release()
    architecture = platform.machine()
    pcName = platform.node()

    cpu = cpuinfo.get_cpu_info()['brand_raw']
    physicalCores = psutil.cpu_count(logical=False)
    logicalCores = psutil.cpu_count(logical=True)

    totalRAM = psutil.virtual_memory().total
    ramAvailable = psutil.virtual_memory().available

    disk = psutil.disk_usage('/')
    total_disk = disk.total
    free_disk = disk.free
    
    success_msg = (f"Sistema: {os} {osVersion} ({pcName})\nCPU: {cpu}\nRAM: {ramAvailable} bytes libres / {totalRAM} bytes totales\nDisco: {free_disk} bytes libres / {total_disk} bytes totales")

    return{
      "status": "success",
      "msg": success_msg,
      "data": {  
        "name": pcName,
        "os_full": f"{os} {osVersion} {architecture}",
        "cpu_model": cpu,
        "cores": {"physical": physicalCores, "logical": logicalCores},
        "ram_total_bytes": totalRAM,
        "ram_free_bytes": ramAvailable,
        "disk_total_bytes": total_disk,
        "disk_free_bytes": free_disk
      }
    }
  except Exception as e:
    return {
      "status": "fail",
      "msg": f"No se pudo obtener la información del sistema: {str(e)}"
    }

def search_file(data):
  logging.info("Searching for a file...")
  rawName = data.get("filename")
  rawPath= data.get("search_path") or "C:\\"

  name = rawName.strip().lower()
  path = rawPath.strip()

  if not name: return {"status": "fail", "msg": f"No file name provided"} 

  results = []
  file_count = 0

  try:
    for root, dirs, files in os.walk(path, onerror=lambda e: None):
      dirs[:] = [d for d in dirs if not check_if_prohibited_path(file_path=os.path.join(root, d))]

      for f in files:
        if len(results) >= 75: return {"status": "success", "msg": f"there {'are' if file_count > 1 else 's'} {file_count} file{'s' if file_count > 1 else ''} with that name", "data": results}

        full_path = os.path.normpath(os.path.join(root, f))
        if check_if_prohibited_path(file_path=full_path):
          continue

        match = False
        if "*" in name or "?" in name:
          match = fnmatch.fnmatch(f.lower(), name)
        else:
          match = name in f.lower()

        if match: 
          if os.path.isfile(full_path):
            file_count += 1
            results.append(full_path)

    return {"status": "success", "msg": f"there {'are' if file_count > 1 else 's'} {file_count} file{'s' if file_count > 1 else ''} with that name", "data": results}

  except Exception as e:
    return {"status": "fail", "msg": f"Fail while searching file. Error:{str(e)}"} 

def create_file(data):
  logging.info("Creating a new file...")
  rawPath = data.get("path")
  path = os.path.normpath(rawPath.strip())
  content = data.get("content")

  if not path: return {"status": "fail", "msg": "The path provided is empty"}

  if check_if_prohibited_path(file_path=path):
    return {"status": "fail", "msg": "Cannot create the file because is in the prohibited path"}

  folder = os.path.dirname(path)

  if folder:
    os.makedirs(folder, exist_ok=True)

  try:
    with open(path, "x", encoding="utf-8") as f:
      f.write(content)

    return {"status": "success", "msg": f"File created successfully at {path}"}

  except FileExistsError:
    return {"status": "fail", "msg": f"There's a file name {os.path.basename(path)}"}
  
  except Exception as e:
    return {"status": "fail", "msg": f"An error has occured. {str(e)}"}

def move_file(datas):
  logging.info("Moving files...")
  results = []
  successes = 0
  fails = 0

  for data in datas:
    rawFile_path = data.get("file_path")
    if not rawFile_path:
      results.append({"file_status": "fail", "msg": "No file path provided"})
      continue
    
    rawDest_path = data.get("dest_path")
    if not rawDest_path:
      results.append({"file_status": "fail", "msg": "No file destination provided"})
      continue

    dest_path = os.path.normpath(rawDest_path)
    file_path = os.path.normpath(rawFile_path)

    isProhibited = check_if_prohibited_path(file_path=file_path, dest_path=dest_path)
    if isProhibited:
      continue

    if not os.path.exists(file_path):
      results.append({"file_status": "fail", "msg": "The file doesn't exist"})
      fails += 1
      continue

    folder = os.path.dirname(dest_path)
    if folder:
      os.makedirs(folder, exist_ok=True)
    
    try:
      shutil.move(file_path, dest_path)
      successes += 1
      results.append({"file_status": "success", "msg": f"The file has moved successfully"})

    except Exception as e:
      fails += 1
      results.append({"file_status": "fail", "msg": f"An error has ocurred while moving the file. Error: {str(e)}"})

  if successes == (successes + fails):
    status = "success"
  elif successes > 0 and fails > 0:
    status = "partial"
  else:
    status = "fail"

  return {"status": status, "msg": f"{successes}/{successes+fails} files move\nResults: {results}", "data": results}

def copy_file(datas):
  logging.info("Copying files...")
  if not datas: return {"status": "fail", "msg": "No data provided"}
  results = []
  successes = 0
  fails = 0

  for data in datas:
    rawFile_path = data.get("file_path")
    if not rawFile_path:
      results.append({"copy_status": "fail", "msg": "No file path provided"})
      continue
    
    rawDest_path = data.get("dest_path")
    if not rawDest_path:
      results.append({"copy_status": "fail", "msg": "No destination path provided"}) 
      continue
    
    file_path = os.path.normpath(rawFile_path)
    dest_path = os.path.normpath(rawDest_path)

    if check_if_prohibited_path(file_path=file_path, dest_path=dest_path):
      fails += 1
      results.append({"copy_status": "fail", "msg": "The path is prohibited"})
      continue

    if not os.path.exists(file_path):
      fails += 1
      results.append({"copy_status": "fail", "msg": "The file doesn't exist"})
      continue
    

    folder = os.path.dirname(dest_path)
    if not os.path.exists(folder):
      os.makedirs(folder)

    cycles = 1
    while os.path.exists(dest_path):
      rawBasename = os.path.basename(dest_path)
      basename = os.path.splitext(rawBasename)[0]
      ext = os.path.splitext(rawBasename)[1]

      dest_path = os.path.join(folder, f"{basename}_copy_{cycles}{ext}")
      cycles += 1
    
    try:
      shutil.copy2(file_path, dest_path)
      results.append({"copy_status": "success", "msg": "file copy saved"})
      successes += 1
    except Exception as e:
      fails += 1
      results.append({"copy_status": "fail", "msg": f"An error has ocurred while copying the file. Error: {str(e)}"})
  
  if successes == (successes + fails):
    status = "success"
  elif successes > 0 and fails > 0:
    status = "partial"
  else:
    status = "fail"

  return {"status": status, "msg": f"{successes}/{successes + fails} files copied", "data": results}

def list_dir(path):
  logging.info(f"Listing directory: {path}")
  clean_path = path.strip()
  if not clean_path: return {"status": "fail", "msg": "The path provided is empty"}

  if not os.path.exists(clean_path): return {"status": "fail", "msg": "The path doesn't exist"}

  results = []
  try:
    with os.scandir(clean_path) as entries:
      for entry in entries:
        type = "other"
        if entry.is_file():
          type = "file"
        elif entry.is_dir():
          type = "directory"

        results.append({
          "fileName": entry.name,
          "fileExtension": os.path.splitext(entry.name)[1],
          "filePath": entry.path,
          "type": type,
          "size_bytes": entry.stat().st_size
        })
    return {"status": "success", "msg": "the scan has completed successfully.", "data": results}

  except Exception as e:
    return {"status": "fail", "msg": f"Fail to list the directory. Error {str(e)}"}

def delete_file(paths:list):
  logging.info("Deleting files...")
  results = []
  fails = 0
  success = 0

  for path in paths:
    clean_path = path.strip()
    path = os.path.normpath(clean_path)

    if not path: 
      results.append({"deleted_status": "not_deleted", "msg": "The path provided is empty"})
      continue

    if not os.path.exists(path): 
      results.append({"deleted_status": "not_deleted", "msg": "The file doesn't exist"})
      fails+=1
      continue 

    isProhibited = check_if_prohibited_path(file_path=path)
    if isProhibited:
      results.append({"deleted_status": "not_deleted", "msg": "The path is prohibited from deletion"})
      fails+=1
      continue

    try:
      send2trash(path)
      results.append({"deleted_status": "deleted", "msg": "File deleted"})
      success+=1

    except OSError:
      results.append({"deleted_status": "not_deleted", "msg": f"Cannot delete {path} due to a permission trouble"})
      fails+=1

    except Exception as e:
      results.append({"deleted_status": "not_deleted", "msg": f"Cannot delete the file on {path}. Error: {str(e)}"})
      fails+=1
  
  if success == (success + fails):
    status = "success"
  elif success < (success + fails) and success > 0:
    status = "partial"
  else:
    status = "fail"

  return {"status": status, "msg": F"the results are: Success: {success} Fails: {fails}", "data": results}

def get_file_info(path):
  logging.info(f"Getting file info for: {path}")
  clean_path = path.strip().rstrip("/\\")
  if not clean_path: return {"status": "fail", "msg": "The path provided is empty"}

  if not os.path.exists(clean_path): return {"status": "fail", "msg": "The file doesn't exist"}

  try:
    fileName = os.path.basename(clean_path)
    size = os.path.getsize(clean_path)
    
    dateCreated = os.path.getctime(clean_path)
    clean_created_date = datetime.datetime.fromtimestamp(dateCreated)

    lastModified = os.path.getmtime(clean_path)
    clean_modified_date = datetime.datetime.fromtimestamp(lastModified)

    fileType = "Unknown"

    if os.path.isfile(clean_path):
      fileType = "file"
    
    elif os.path.isdir(clean_path):
      fileType = "directory"
    

    success_msg = f"Filename: {fileName}\nType: {fileType}\nsize: {size} bytes\nCreated at: {clean_created_date}"

    return {"status": "success", 
            "msg": success_msg, 
            "data": {
              "fileName": fileName,
              "file_type": fileType,
              "size": size,
              "date_created": clean_created_date.strftime("%Y-%m-%d %H:%M:%S"),
              "last_modified": clean_modified_date.strftime("%Y-%m-%d %H:%M:%S"),
              "file_type": fileType
            }
          }
  except Exception as e:
    return {"status": "fail", "msg": f"There was an error while getting the file info: {str(e)}"}

def create_folder(rawPath):
  logging.info(f"Creating folder: {rawPath}")
  clean_path = rawPath.strip()
  if not clean_path: return {"status": "fail", "msg": "The path provided is empty"}

  path = os.path.normpath(clean_path)
  if not path: return {"status": "fail", "msg": "The path provided is empty"}

  isProhibited = check_if_prohibited_path(file_path=path)
  if isProhibited: return {"status": "fail", "msg": "Cannot create the folders because is in the prohibited path"}

  try:
    os.makedirs(path, exist_ok=True)

    full_path = os.path.abspath(path)
    return {"status":"success", "msg":f"Folder created at {full_path}"}

  except PermissionError:
        return {"status": "fail", "msg": "Permission denied. Loki cannot write in that directory."}
  except Exception as e:
    return {"status": "fail", "msg": f"Cannot create the folder. Error: {str(e)}"}

def analyze_file(datas):
  logging.info("Analyzing files...")
  results = []
  successes = 0
  fails = 0

  for data in datas:
    rawPath = data.get("path")

    if not rawPath:
      fails += 1
      results.append({"analysis_status": "fail", "msg": "No path provided"})
      continue
  
    normPath = rawPath.strip()
    path = os.path.normpath(normPath)

    if check_if_prohibited_path(file_path=path):
      fails += 1
      results.append({"analysis_status": "fail", "msg": "The path is prohibited"})
      continue

    try:
      if os.path.getsize(path) > 20971520:
        fails += 1
        results.append({"analysis_status": "fail", "msg": "Cannot read a file bigger than 20MB"})
        continue

      with open(path, 'rb') as f:
        binary = f.read(10000)

      encode = chardet.detect(binary)
      enc = encode.get("encoding") or 'utf-8'

      with open(path, 'r', encoding=enc, errors='replace') as f:
        file_content = f.read()

      successes += 1
      results.append({"analysis_status":"success", "msg": file_content})

    except FileNotFoundError:
      fails += 1
      results.append({"analysis_status": "fail", "msg": "File not found"})

    except Exception as e:
      fails += 1
      results.append({"analysis_status": "fail", "msg": f"An error has occured. Error: {str(e)}"})

  if successes == (successes + fails):
    status = "success"
  elif successes > 0 and fails > 0:
    status = "partial"
  else:
    status = "fail"

  return {"status": status, "msg": f"{successes}/{successes + fails} files analyzed", "data": results} 

def open_path(rawPath):
  logging.info(f"Action Execution: open_path with rawPath='{rawPath}'")
  try:
    if not rawPath:
      return {"status": "fail", "msg": "no path provided"}

    if isinstance(rawPath, dict):
      path_str = rawPath.get("path") or rawPath.get("filepath") or next(iter(rawPath.values()), "")
    else:
      path_str = str(rawPath)

    clean_path = path_str.strip().strip('"').strip("'")
    path = os.path.normpath(clean_path)

    logging.info(f"Processed path to open: '{path}'")

    if not os.path.exists(path):
      logging.error(f"Path does not exist: {path}")
      return {"status": "fail", "msg": f"The path provided doesn't exist: {path}"}
    
    isProhibited = check_if_prohibited_path(file_path=path)
    if isProhibited: return {"status": "fail", "msg": "Cannot open path because is prohibited"}

    os.startfile(path)
    return {"status": "success", "msg": "file open successfully in default app"}
    
  except PermissionError:
    logging.error("Permission error while opening path.")
    return {"status": "fail", "msg": "Agent doesn't have enough permission to execute the action"}

  except Exception as e:
    logging.error(f"Error in open_path: {str(e)}", exc_info=True)
    return {"status": "fail", "msg": f"Error while opening file. Error: {str(e)}"}


#=============== Web logic ===============
def open_url(url):
  """
    Function to open a link on the default browser
  """
  logging.info(f"Opening URL: {url}")
  clean_url = unquote(url)

  if clean_url.startswith("http"):
    webbrowser.open(clean_url)
  elif "." in clean_url and " " not in clean_url:
    webbrowser.open(f"https://{clean_url}")
  else:
    webbrowser.open(f"https://www.google.com/search?q={clean_url}")

  return {"status": "success", "msg": f"searching {clean_url} on your default browser"}

def get_web_content(rawUrl):
  logging.info(f"Overview: Getting web content from {rawUrl}")
  cleanUrl = rawUrl.strip().lower()
  url = cleanUrl if cleanUrl.startswith("http") else f"https://{cleanUrl}"

  logging.info("Execution - First Path Start: Attempting to fetch using standard requests")
  try: 
    url_content = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"}, timeout=60)
  except Exception as e:
    logging.error(f"Execution - First Path End (Negative): Network exception - {str(e)}")
    return {"status": "fail", "msg": f"Cannot access to the website. Error: {str(e)}"}

  if url_content.status_code not in [200, 201]:
    logging.error(f"Execution - First Path End (Negative): Bad status code {url_content.status_code}")
    return {"status": "fail", "msg": f"Cannot access to the website. Error {url_content.status_code}"}

  url_html = url_content.text

  url_parsed = BeautifulSoup(url_html, "html.parser")
  url_text = url_parsed.get_text(separator=" ", strip = True)

  if len(url_text) > 1000: 
    logging.info("Execution - First Path End (Positive): Fetched and parsed text successfully")
    return {"status": "success", "msg": "website analyzed with request", "data": url_text}

  else: 
    logging.info("Execution - Second Path Start: Moving to headless browser rendering via Playwright")
    with sync_playwright() as p:
      browser = p.chromium.launch(headless=True)
          
      try:
        context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        page = context.new_page()

        page.goto(url, wait_until="domcontentloaded", timeout=60000)
              
        url_html = page.content() 
        
        url_parsed = BeautifulSoup(url_html, "html.parser")
        url_text = url_parsed.get_text(separator=" ", strip=True)

        logging.info("Execution - Second Path End (Positive): Page fully rendered and extracted via Playwright")
        return {"status": "success", "msg": "website analyzed with ", "data": url_text}

      except Exception as e:
        logging.error(f"Execution - Second Path End (Negative): Playwright rendering exception - {str(e)}")
        return {"status": "fail", "msg": f"Error while rendering the web: {str(e)}"}
          
      finally:
        browser.close()  

def search_video(rawReference):
  logging.info("Search youtube video function executed")
  reference = rawReference.strip().lower()

  if not reference:
    logging.error("Failed while getting the searching reference. It seems there's no reference")
    return {"status": "fail", "msg": "Cannot find a video without a reference."}
  
  ydl_ops = {
    "quiet": True,
    "extract_flat": True,
    "force_generic_extractor": True
  }

  try:    
    with yt_dlp.YoutubeDL(ydl_ops) as ydl:
      logging.info("Searching for video...")
      searchingResults = ydl.extract_info(f"ytsearch1:{reference}", download=False)
      
      if 'entries' in searchingResults:
        result = searchingResults['entries'][0]
        video_data = {
        'video_url': result['url'] if result['url'].startswith("https://www.youtube.com/watch?v=") else f"https://www.youtube.com/watch?v={result['url']}",
        'video_title': result['title'],
        'video_duration': result['duration'],
        'channel_name': result['channel'],
        'channel_url': result['channel_url']
        }
        
        logging.info("Video found")  
        return {"status": "success", "msg": "Video found", "data": video_data}

      else:
        logging.error("Video not found")
        return {"status": "fail", "msg": "No video found"}
  except Exception as e:
    logging.error(f"The search youtube video function has failed. {str(e)}")
    return {"status": "fail", "msg": f"There was an error while seaching. Error: {str(e)}"}  

#=============== Apps logic =============== 
def load_apps():
  """
    Function to load the app dictionary 
  """
  json_route = os.path.join("utils", "apps.json")
  try:
    with open(json_route, "r") as f:
      data = json.load(f)
      return data.get("apps",{})
  except FileNotFoundError:
    logging.error("Error: No se encontro utils/apps.json")
    return {}
  except json.JSONDecodeError:
    logging.error("Error: El archivo apps.json tiene un error de formato.")
    return {}

APPS_CONFIG = load_apps()

def save_app(app_name, route):
  logging.info(f"Saving app config: {app_name}")
  global APPS_CONFIG
  route_json = os.path.join("utils", "apps.json")
  try:
    with open(route_json, "r") as f:
      data = json.load(f)
      
    if "apps" not in data:
        data["apps"] = {}
    data["apps"][app_name] = route

    with open(route_json, "w") as f:
      json.dump(data, f, indent=4)

    APPS_CONFIG[app_name] = route
    return True

  except Exception as e:
    logging.error(f"Failed to save the app on the DB\nError: {e}")
    return False

def find_app_on_disk(app_name):
    """Escanea carpetas comunes de Windows para encontrar el .exe."""
    logging.info(f"Searching app on disk: {app_name}")
    search_dirs = [
        os.environ.get("ProgramFiles", "C:\\Program Files"),
        os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"),
        "C:\\"
    ]

    executable = f"{app_name}.exe".lower()
    
    for base_dir in search_dirs:
        if not os.path.exists(base_dir): continue
        
        for root, dirs, files in os.walk(base_dir, topdown=True):
            dirs[:] = [d for d in dirs if not check_if_prohibited_path(file_path=os.path.join(root, d))]
            
            for f in files:
                if f.lower() == executable:
                    full_path = os.path.join(root, f)
                    if os.path.isfile(full_path):
                        return full_path
    return None

def open_app(rawApp):
  """
    Function to open an App
  """
  logging.info(f"Opening app: {rawApp}")
  app = rawApp.removesuffix(".exe")
  apps_lower = { k.lower(): v for k, v in APPS_CONFIG.items() }
  target_name = app.lower()

  try:
    if target_name in apps_lower:
      route = apps_lower[target_name]
      if route and os.path.exists(route):
        subprocess.Popen(f'"{route}"', shell=True)
        return {"status": "success", "msg": f"Opening {app}..."}
      

    system_path = shutil.which(f"{app}.exe")
    if system_path:
      save_app(app, system_path)
      subprocess.Popen(f'"{system_path}"', shell=True)
      return {"status": "success", "msg": f"Opening {app}..."}

    found_route = find_app_on_disk(app)
    if found_route:
      save_app(app, found_route)
      subprocess.Popen(f'"{found_route}"', shell=True)
      return {"status": "success", "msg": f"Opening {app}..."}

    return {"status": "fail", "msg": f"Could not find executable for '{app}' on the system."}

  except Exception as e:
    return {"status": "fail", "msg": f"Failed to open {app}\n Error: {e}"}

def close_app(app):
    logging.info(f"Closing app: {app}")
    app_clean = app.lower().removesuffix(".exe")
    apps_lower = { k.lower(): v for k, v in APPS_CONFIG.items() }
    
    if app_clean in apps_lower:
        route = apps_lower[app_clean]
        if not route:
            return {"status": "fail", "msg": f"There's no route for {app} in the configuration file"}
        process_name = os.path.basename(route).removesuffix(".exe")
    else:
        process_name = app_clean

    apps_prohibited = ["python", "pythonw", "py", "powershell", "cmd", "taskmgr"]
    if process_name.lower() in apps_prohibited:
        return {"status": "fail", "msg": "I cannot close this process, it is vital for my existence, sir."}

    check_command = f"powershell -Command \"Get-Process -Name '{process_name}' -ErrorAction SilentlyContinue\""
    check_result = execute_command(check_command)

    if not check_result["output"] or "not found" in check_result["output"].lower():
        return {"status": "success", "msg": f"Sir, {app} is not currently running."}

    stop_command = f"powershell -Command \"Stop-Process -Name '{process_name}' -Force\""
    stop_result = execute_command(stop_command)

    if stop_result["status"] == "success":
        return {"status": "success", "msg": f"{app} has been closed successfully, sir."}
    else:
        return {"status": "fail", "msg": f"I found the process, but I couldn't kill it. Error: {stop_result['output']}"}


