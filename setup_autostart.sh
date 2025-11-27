#!/bin/bash

# Crypto Indicator Autostart Setup Script
# This script sets up the crypto indicator to start automatically on login

echo "🚀 Setting up Crypto Price Indicator Autostart..."

# Get the current directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Create autostart directory
mkdir -p ~/.config/autostart

# Create the .desktop file
cat > ~/.config/autostart/crypto-indicator.desktop << EOF
[Desktop Entry]
Type=Application
Name=Crypto Price Indicator
Comment=Real-time cryptocurrency price tracker
Exec=$SCRIPT_DIR/env/bin/python $SCRIPT_DIR/main.py
Icon=$SCRIPT_DIR/crypto.png
Terminal=false
Categories=Utility;
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF

# Make it executable
chmod +x ~/.config/autostart/crypto-indicator.desktop

echo "✅ Autostart setup complete!"
echo "📍 Desktop file created: ~/.config/autostart/crypto-indicator.desktop"
echo ""
echo "The indicator will start automatically on your next login."
echo "To test now, run: gtk-launch crypto-indicator"
