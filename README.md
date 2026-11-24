# lokIA en Python 3.15

El proyecto usa Windows de 64 bits y Python 3.15. `PyAudio` 0.2.14 no publica una rueda para Python 3.15 en PyPI, por lo que se compila desde el paquete fuente. Esa compilación necesita Visual Studio Build Tools con C++ y PortAudio.

Preparación desde PowerShell, en la raíz del proyecto:

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\python.exe -m ensurepip --upgrade
git clone --depth 1 https://github.com/microsoft/vcpkg.git .vcpkg
.\.vcpkg\bootstrap-vcpkg.bat -disableMetrics
.\.vcpkg\vcpkg.exe install portaudio:x64-windows-static --classic
$env:VCPKG_PATH = (Resolve-Path .\.vcpkg\installed\x64-windows-static).Path
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

`VCPKG_PATH` debe estar definido en la sesión de PowerShell donde se instala `PyAudio`. Después de la instalación no hace falta para ejecutar el proyecto. Si el entorno virtual ya existe, se puede omitir el primer comando.

Para iniciar la aplicación:

```powershell
.\.venv\Scripts\python.exe main.py
```

Los modelos de Vosk y el motor de voz Piper deben estar disponibles en las rutas que espera el proyecto.
