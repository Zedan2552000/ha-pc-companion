import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import requests
import threading
import time
import os
import json

# Configuration
CONFIG_FILE = "config.json"
DEFAULT_CONFIG = {
    "ha_url": "http://192.168.1.100:8123",
    "ha_token": "",
    "update_interval": 5
}

class HAPCCompanion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HA PC Companion")
        self.geometry("400x550")
        self.configure(bg="#0f172a")
        
        self.config = self.load_config()
        self.running = True
        
        self.setup_ui()
        
        # Start background thread for monitoring
        self.monitor_thread = threading.Thread(target=self.system_monitor, daemon=True)
        self.monitor_thread.start()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return DEFAULT_CONFIG

    def save_config(self):
        self.config["ha_url"] = self.url_entry.get()
        self.config["ha_token"] = self.token_entry.get()
        with open(CONFIG_FILE, 'w') as f:
            json.dump(self.config, f)
        messagebox.showinfo("Success", "Configuration Saved!")

    def setup_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background='#0f172a', foreground='white', font=('Inter', 10))
        style.configure('Header.TLabel', font=('Inter', 16, 'bold'))
        style.configure('TButton', font=('Inter', 10))

        # Header
        ttk.Label(self, text="🖥️ HA PC Companion", style='Header.TLabel').pack(pady=20)

        # Config Frame
        config_frame = tk.Frame(self, bg="#1e293b", padx=15, pady=15)
        config_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Label(config_frame, text="Home Assistant URL:", background="#1e293b").pack(anchor="w")
        self.url_entry = ttk.Entry(config_frame, width=40)
        self.url_entry.insert(0, self.config.get("ha_url", ""))
        self.url_entry.pack(pady=5)

        ttk.Label(config_frame, text="Long-Lived Access Token:", background="#1e293b").pack(anchor="w")
        self.token_entry = ttk.Entry(config_frame, width=40, show="*")
        self.token_entry.insert(0, self.config.get("ha_token", ""))
        self.token_entry.pack(pady=5)

        ttk.Button(config_frame, text="Save Settings", command=self.save_config).pack(pady=10)

        # Status Frame
        status_frame = tk.Frame(self, bg="#1e293b", padx=15, pady=15)
        status_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Label(status_frame, text="📊 System Status", style='Header.TLabel', background="#1e293b").pack(pady=5)
        
        self.cpu_label = ttk.Label(status_frame, text="CPU: 0%", background="#1e293b")
        self.cpu_label.pack(anchor="w")
        
        self.ram_label = ttk.Label(status_frame, text="RAM: 0%", background="#1e293b")
        self.ram_label.pack(anchor="w")
        
        self.game_label = ttk.Label(status_frame, text="Active Game: None", background="#1e293b")
        self.game_label.pack(anchor="w")
        
        # Actions
        action_frame = tk.Frame(self, bg="#0f172a")
        action_frame.pack(fill="x", padx=20, pady=20)
        
        ttk.Button(action_frame, text="Test Connection", command=self.test_connection).pack(fill="x", pady=5)

    def test_connection(self):
        url = f"{self.url_entry.get()}/api/"
        headers = {"Authorization": f"Bearer {self.token_entry.get()}", "Content-Type": "application/json"}
        try:
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code == 200:
                messagebox.showinfo("Success", "Connected to Home Assistant!")
            else:
                messagebox.showerror("Error", f"Failed: HTTP {response.status_code}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def detect_games(self):
        """Very basic game detection looking for common executable names"""
        known_games = ['Steam.exe', 'EpicGamesLauncher.exe', 'r5apex.exe', 'csgo.exe', 'Cyberpunk2077.exe']
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] in known_games:
                return proc.info['name']
        return "None"

    def system_monitor(self):
        while self.running:
            try:
                cpu = psutil.cpu_percent(interval=1)
                ram = psutil.virtual_memory().percent
                game = self.detect_games()
                
                # Update UI
                self.cpu_label.config(text=f"CPU: {cpu}%")
                self.ram_label.config(text=f"RAM: {ram}%")
                self.game_label.config(text=f"Active Game: {game}")
                
                # Send to HA (if configured)
                token = self.config.get("ha_token")
                base_url = self.config.get("ha_url")
                
                if token and base_url:
                    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
                    
                    # Update Sensor
                    data = {"state": cpu, "attributes": {"unit_of_measurement": "%", "friendly_name": "PC CPU"}}
                    requests.post(f"{base_url}/api/states/sensor.pc_companion_cpu", headers=headers, json=data, timeout=2)
                    
                    data = {"state": game, "attributes": {"friendly_name": "PC Active Game"}}
                    requests.post(f"{base_url}/api/states/sensor.pc_companion_game", headers=headers, json=data, timeout=2)

            except Exception as e:
                pass
                
            time.sleep(self.config.get("update_interval", 5))

if __name__ == "__main__":
    app = HAPCCompanion()
    app.mainloop()
