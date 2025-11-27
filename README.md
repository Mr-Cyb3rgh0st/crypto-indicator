# 🚀 Crypto Price Indicator

A real-time cryptocurrency price tracking system tray indicator for Linux with customizable price alerts and dark theme support.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Features

- **📊 Real-time Price Tracking** - Live price updates via Binance WebSocket
- **🔔 Customizable Alerts** - Set price thresholds for notifications
- **➕ Dynamic Coin Management** - Add/remove cryptocurrencies via UI
- **🎨 Dark Theme Support** - Auto-adapts to GNOME theme
- **💾 Persistent Configuration** - Settings saved automatically
- **🔊 Sound Alerts** - Audio notifications when targets hit
- **📈 Trend Indicators** - Up/down arrows showing price movement

## 📸 Screenshots

![Crypto Indicator Screenshot](crypto.png)

## 🔧 Requirements

- Python 3.8+
- GTK 3+ with AppIndicator3
- GNOME Desktop Environment (for theme detection)
- SoX (for sound playback)

### System Dependencies

```bash
sudo apt install python3-gi gir1.2-appindicator3-0.1 gir1.2-notify-0.7 sox
```

### Python Dependencies

```bash
pip install -r requirements.txt
```

## 📦 Installation

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/crypto-indicator.git
cd crypto-indicator
```

2. **Set up virtual environment:**
```bash
python3 -m venv env
source env/bin/activate
```

3. **Install dependencies:**
```bash
pip install websocket-client colorama
```

4. **Add your icon and sound files:**
- Place `crypto.png` in the project directory
- Place `alert.wav` in the project directory

5. **Run the application:**
```bash
python main.py
```

## 🚀 Usage

### Starting the Indicator

```bash
cd crypto-indicator
source env/bin/activate
python main.py
```

The indicator will appear in your system tray showing real-time cryptocurrency prices.

## 🔄 Autostart Setup

To make the indicator start automatically when you log in:

### Method 1: Using Autostart (Recommended)

1. **Create autostart directory:**
```bash
mkdir -p ~/.config/autostart
```

2. **Create the .desktop file:**
```bash
cat > ~/.config/autostart/crypto-indicator.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=Crypto Price Indicator
Comment=Real-time cryptocurrency price tracker
Exec=/home/YOUR_USERNAME/crypto-indicator/env/bin/python /home/YOUR_USERNAME/crypto-indicator/main.py
Icon=/home/YOUR_USERNAME/crypto-indicator/crypto.png
Terminal=false
Categories=Utility;
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF
```

3. **Replace YOUR_USERNAME with your actual username:**
```bash
sed -i "s|YOUR_USERNAME|$USER|g" ~/.config/autostart/crypto-indicator.desktop
```

4. **Make it executable:**
```bash
chmod +x ~/.config/autostart/crypto-indicator.desktop
```

5. **Test it:** Log out and log back in, or run:
```bash
gtk-launch crypto-indicator
```

### Method 2: Using Systemd User Service

1. **Create systemd user directory:**
```bash
mkdir -p ~/.config/systemd/user
```

2. **Create service file:**
```bash
cat > ~/.config/systemd/user/crypto-indicator.service << EOF
[Unit]
Description=Crypto Price Indicator
After=graphical-session.target

[Service]
Type=simple
ExecStart=/home/$USER/crypto-indicator/env/bin/python /home/$USER/crypto-indicator/main.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
EOF
```

3. **Enable and start the service:**
```bash
systemctl --user enable crypto-indicator.service
systemctl --user start crypto-indicator.service
```

4. **Check status:**
```bash
systemctl --user status crypto-indicator.service
```

### Removing Autostart

**For .desktop method:**
```bash
rm ~/.config/autostart/crypto-indicator.desktop
```

**For systemd method:**
```bash
systemctl --user stop crypto-indicator.service
systemctl --user disable crypto-indicator.service
rm ~/.config/systemd/user/crypto-indicator.service
```

## 🗑️ Complete Uninstall Guide

To completely remove the crypto indicator from your system:

### 1. Stop Running Instance
```bash
pkill -f main.py
```

### 2. Remove Autostart (if configured)
```bash
# Remove .desktop file
rm ~/.config/autostart/crypto-indicator.desktop

# OR remove systemd service
systemctl --user stop crypto-indicator.service
systemctl --user disable crypto-indicator.service
rm ~/.config/systemd/user/crypto-indicator.service
```

### 3. Remove Configuration Files
```bash
rm -rf ~/.config/crypto_indicator/
```

### 4. Remove Application Files
```bash
cd ~
rm -rf crypto-indicator/
```

### 5. (Optional) Remove System Dependencies
```bash
# Only if not used by other applications
sudo apt remove python3-gi gir1.2-appindicator3-0.1 gir1.2-notify-0.7 sox
```

### Menu Options

Right-click the indicator to access:

- **Show Current Targets** - View all configured price alerts
- **Add Coin...** - Add new cryptocurrency to track
- **Remove Coin...** - Remove tracked cryptocurrency
- **Configure Targets** - Set price alert thresholds
- **About** - View app information
- **Quit** - Exit application

### Adding Cryptocurrencies

1. Right-click indicator → **Add Coin...**
2. Enter symbol in lowercase (e.g., `ethusdt`, `bnbusdt`, `solusdt`)
3. Symbol must end with `usdt`
4. Click **Add**

### Setting Price Alerts

1. Right-click indicator → **Configure Targets**
2. Select your cryptocurrency
3. Set **Alert when Above** for upper threshold
4. Set **Alert when Below** for lower threshold
5. Leave empty to disable an alert
6. Click **OK** to save

### Removing Cryptocurrencies

1. Right-click indicator → **Remove Coin...**
2. Select coin from dropdown
3. Confirm removal
4. (Note: Cannot remove last coin)

## ⚙️ Configuration

Configuration is stored in `~/.config/crypto_indicator/config.json`

### Example Configuration

```json
{
  "symbols": ["btcusdt", "ethusdt", "bnbusdt"],
  "targets": {
    "btcusdt": {
      "above": 100000,
      "below": 90000
    },
    "ethusdt": {
      "above": 4000,
      "below": 3500
    },
    "bnbusdt": {
      "above": null,
      "below": null
    }
  }
}
```

### Supported Symbols

Any Binance USDT trading pair:
- `btcusdt` - Bitcoin
- `ethusdt` - Ethereum
- `bnbusdt` - Binance Coin
- `solusdt` - Solana
- `adausdt` - Cardano
- And many more...

## 🎨 Dark Theme

The application automatically detects your GNOME theme and applies dark styling to all dialogs when dark mode is enabled.

To enable dark theme in GNOME:
```bash
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
```

## 🔔 Notifications

Notifications trigger when:
1. Price crosses **above** threshold (previously below)
2. Price crosses **below** threshold (previously above)
3. Notification flag resets when price moves back

Sound alerts play using the `alert.wav` file.

## 🐛 Troubleshooting

### Indicator Not Showing
- Ensure AppIndicator3 is installed
- Check if running on supported desktop environment

### No Sound Alerts
- Install SoX: `sudo apt install sox`
- Verify `alert.wav` exists in project directory

### WebSocket Connection Issues
- Check internet connection
- Verify Binance API is accessible

### Config Not Saving
- Check write permissions for `~/.config/crypto_indicator/`
- Verify disk space available

## 🛠️ Development

### Project Structure

```
crypto-indicator/
├── crypto_indicator_pro.py    # Main application
├── crypto.png                  # App icon
├── alert.wav                   # Alert sound
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

### Running in Development

```bash
source env/bin/activate
python main.py
```

## 📝 License

MIT License - feel free to use and modify!

## 👤 Author

**Mr. Cyb3rGh0st**

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📜 Changelog

### v1.0.0 (2025-01-27)
- Initial release
- Real-time price tracking
- Customizable alerts
- Add/remove coins dynamically
- Dark theme support
- Configuration persistence

## ⭐ Show your support

Give a ⭐️ if this project helped you!

---

Made with ❤️ by Mr. Cyb3rGh0st
