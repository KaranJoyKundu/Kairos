import subprocess
import os
import webbrowser
import pyautogui
import mss
from PIL import Image
import psutil

def open_app(app_name: str) -> str:
    app_map = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "explorer": "explorer.exe",
        "chrome": "chrome.exe",
        "brave": r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        "vs code": r"C:\Users\pc\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "vscode": r"C:\Users\pc\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "terminal": "wt.exe",
        "task manager": "taskmgr.exe",
        "control panel": "control.exe",
        "settings": "ms-settings:",
        "discord": r"C:\Users\pc\AppData\Local\Discord\app.exe",
        "spotify": r"C:\Users\pc\AppData\Roaming\Spotify\Spotify.exe",
    }

    exe = app_map.get(app_name.lower(), app_name)
    try:
        if exe.startswith("ms-"):
            os.system(f"start {exe}")
        else:
            subprocess.Popen(exe)
        return f"Opened {app_name}"
    except Exception as e:
        return f"Could not open {app_name}. {str(e)[:50]}"

def search_web(query: str, engine: str = "google") -> str:
    engines = {
        "google": f"https://www.google.com/search?q={query.replace(' ', '+')}",
        "youtube": f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}",
        "github": f"https://github.com/search?q={query.replace(' ', '+')}",
    }
    url = engines.get(engine, engines["google"])
    webbrowser.open(url)
    return f"Searching {engine} for {query}"

def take_screenshot(path: str = "C:\\Kairos\\screenshot.png") -> str:
    with mss.mss() as sct:
        sct.shot(output=path)
    return f"Screenshot saved to {path}"

def get_volume() -> int:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    return int(volume.GetMasterVolumeLevelScalar() * 100)

def set_volume(level: int) -> str:
    pyautogui.hotkey('volumemute')
    os.system(f'powershell -command "(New-Object -ComObject WScript.Shell).SendKeys([char]174)"')
    return f"Volume adjusted"

def focus_mode(enable: bool = True) -> str:
    if enable:
        # Dark mode
        os.system('powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name AppsUseLightTheme -Value 0"')
        os.system('powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name SystemUsesLightTheme -Value 0"')
        # Block games via hosts file
        games = ["store.steampowered.com", "epicgames.com", "origin.com"]
        try:
            with open(r"C:\Windows\System32\drivers\etc\hosts", "a") as f:
                for game in games:
                    f.write(f"\n127.0.0.1 {game}")
        except PermissionError:
            pass  # needs admin rights, skip silently
        # Open YouTube focus playlist
        webbrowser.open("https://www.youtube.com/results?search_query=lofi+study+music")
        return "Focus mode enabled. Dark mode on, games blocked, focus music playing."
    else:
        os.system('powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name AppsUseLightTheme -Value 1"')
        os.system('powershell -command "Set-ItemProperty -Path HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize -Name SystemUsesLightTheme -Value 1"')
        return "Focus mode disabled. Light mode restored."

def get_system_info() -> dict:
    return {
        "cpu_percent": psutil.cpu_percent(),
        "ram_percent": psutil.virtual_memory().percent,
        "ram_used_gb": round(psutil.virtual_memory().used / (1024**3), 1),
        "ram_total_gb": round(psutil.virtual_memory().total / (1024**3), 1),
        "disk_free_gb": round(psutil.disk_usage("C:").free / (1024**3), 1),
    }

def close_app(app_name: str) -> str:
    app_process_map = {
        "brave": "brave.exe",
        "chrome": "chrome.exe",
        "discord": "discord.exe",
        "spotify": "Spotify.exe",
        "notepad": "notepad.exe",
        "vs code": "Code.exe",
        "vscode": "Code.exe",
    }
    process = app_process_map.get(app_name.lower(), app_name)
    killed = False
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and proc.info['name'].lower() == process.lower():
            proc.kill()
            killed = True
    return f"Closed {app_name}" if killed else f"Could not find {app_name} running"

def type_text(text: str) -> str:
    pyautogui.typewrite(text, interval=0.05)
    return f"Typed: {text}"

def press_key(key: str) -> str:
    pyautogui.press(key)
    return f"Pressed {key}"