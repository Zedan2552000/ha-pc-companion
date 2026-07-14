# 🖥️ Home Assistant PC Companion

A beautiful, lightweight Desktop Application built with Python that bridges the gap between your Computer and Home Assistant.

## ✨ Features
- **Modern UI:** A clean, dark-themed user interface to manage your settings.
- **Game Detection:** Automatically detects when you launch popular games (Steam, Cyberpunk, CS:GO, etc.) and updates a sensor in Home Assistant so you can trigger automations (like dimming the lights).
- **System Monitoring:** Sends real-time CPU and RAM usage to Home Assistant via REST API.
- **Zero MQTT Required:** Unlike other PC monitors, this uses the native Home Assistant REST API. Just provide your Long-Lived Access Token!

## 🚀 Installation & Usage

1. **Clone this repository:**
   \`\`\`bash
   git clone https://github.com/Zedan2552000/ha-pc-companion.git
   cd ha-pc-companion
   \`\`\`

2. **Install dependencies:**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

3. **Run the app:**
   \`\`\`bash
   python app.py
   \`\`\`

4. **Configure:**
   - Enter your Home Assistant URL (e.g., `http://192.168.1.100:8123`).
   - Create a Long-Lived Access Token in your Home Assistant profile and paste it into the app.
   - Click "Save Settings". The app will immediately start sending data!

## 🏠 Home Assistant Entities Created
The app automatically pushes data to these entities:
- \`sensor.pc_companion_cpu\`
- \`sensor.pc_companion_game\`

You can use these in your automations or Lovelace dashboards.

## 📄 License
MIT License
