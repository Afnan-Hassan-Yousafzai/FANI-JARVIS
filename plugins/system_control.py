import os
import subprocess
import webbrowser
import pyautogui
import win32com.client # pywin32 ka hissa
import pyautogui
import time

def type_text(self, text: str):
    """Types the provided text."""
    time.sleep(1) # App khulne ka wait
    pyautogui.write(text, interval=0.1)
    return f"Typed: {text}"

class SystemControl:
    def __init__(self):
        self.name = "system_control"
        self.shell = win32com.client.Dispatch("WScript.Shell")

    def open_app(self, app_name: str):
        """Opens an application by name using Windows Start Menu search."""
        try:
            # 1. First try opening via standard command
            if "chrome" in app_name.lower():
                subprocess.Popen("start chrome", shell=True)
            elif "notepad" in app_name.lower():
                subprocess.Popen("notepad.exe")
            elif "code" in app_name.lower():
                subprocess.Popen("code .", shell=True) # VS Code
            else:
                # 2. If not standard, use Windows Shell to run app
                self.shell.Run(app_name)
            
            return f"Successfully triggered {app_name}."
        except Exception as e:
            return f"I couldn't open {app_name}. Error: {str(e)}"

    def search_web(self, query: str):
        """Searches the web for a specific query."""
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        return f"Searching for {query} on Google."

  