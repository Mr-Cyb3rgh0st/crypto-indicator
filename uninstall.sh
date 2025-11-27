#!/bin/bash

# Crypto Indicator Uninstall Script
# This script completely removes the crypto indicator and its configuration

echo "🗑️  Uninstalling Crypto Price Indicator..."
echo ""

# Stop any running instances
echo "1. Stopping running instances..."
pkill -f main.py 2>/dev/null
sleep 1
echo "   ✓ Stopped"

# Remove autostart configurations
echo ""
echo "2. Removing autostart configurations..."

# Remove .desktop file
if [ -f ~/.config/autostart/crypto-indicator.desktop ]; then
    rm ~/.config/autostart/crypto-indicator.desktop
    echo "   ✓ Removed .desktop file"
fi

# Remove systemd service
if systemctl --user is-enabled crypto-indicator.service &>/dev/null; then
    systemctl --user stop crypto-indicator.service 2>/dev/null
    systemctl --user disable crypto-indicator.service 2>/dev/null
    rm -f ~/.config/systemd/user/crypto-indicator.service
    echo "   ✓ Removed systemd service"
fi

# Remove configuration directory
echo ""
echo "3. Removing configuration files..."
if [ -d ~/.config/crypto_indicator ]; then
    rm -rf ~/.config/crypto_indicator/
    echo "   ✓ Removed ~/.config/crypto_indicator/"
fi

echo ""
echo "✅ Crypto Price Indicator has been uninstalled!"
echo ""
echo "To remove application files, run:"
echo "   cd ~ && rm -rf crypto-indicator/"
