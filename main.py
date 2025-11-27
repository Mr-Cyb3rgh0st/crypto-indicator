#!/usr/bin/env python3

import gi
gi.require_version("AppIndicator3", "0.1")
gi.require_version("Notify", "0.7")
from gi.repository import AppIndicator3, Gtk, GLib, Notify, Gio, GdkPixbuf
import websocket
import json
import threading
import subprocess
import time
import os
from pathlib import Path

APP_NAME = "Crypto Price Indicator"
APP_VERSION = "1.0.0"
APP_DEVELOPER = "Mr. Cyb3rGh0st"
APP_DESCRIPTION = "Real-time cryptocurrency price tracker with customizable alerts"

ICON_PATH = os.path.expanduser("crypto.png")
SOUND_PATH = os.path.expanduser("alert.wav")

CONFIG_DIR = Path.home() / ".config" / "crypto_indicator"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_SYMBOLS = ["btcusdt", "zecusdt"]

DEFAULT_TARGETS = {
    "btcusdt": {"above": 100000, "below": 90000},
    "zecusdt": {"above": 520, "below": 510},
}

def load_config():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                symbols = config.get("symbols", DEFAULT_SYMBOLS)
                targets = config.get("targets", DEFAULT_TARGETS)
                return symbols, targets
        except Exception as e:
            print(f"Error loading config: {e}")
            return DEFAULT_SYMBOLS.copy(), DEFAULT_TARGETS.copy()
    return DEFAULT_SYMBOLS.copy(), DEFAULT_TARGETS.copy()

def save_config():
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        config = {
            "symbols": SYMBOLS,
            "targets": TARGETS
        }
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"Config saved to {CONFIG_FILE}")
    except Exception as e:
        print(f"Error saving config: {e}")

SYMBOLS, TARGETS = load_config()

def init_price_tracking(symbol):
    if symbol not in prices:
        prices[symbol] = {
            "price": None,
            "last": None,
            "color": "white",
            "notified_above": False,
            "notified_below": False
        }
    if symbol not in TARGETS:
        TARGETS[symbol] = {"above": None, "below": None}

prices = {}

for sym in SYMBOLS:
    init_price_tracking(sym)

Notify.init("Crypto Alerts")

indicator = AppIndicator3.Indicator.new(
    "crypto-pro",
    ICON_PATH,
    AppIndicator3.IndicatorCategory.APPLICATION_STATUS
)
indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)

def is_dark_mode():
    schema = "org.gnome.desktop.interface"
    key = "color-scheme"

    try:
        setting = Gio.Settings.new(schema)
        mode = setting.get_string(key)
        return "dark" in mode.lower()
    except:
        return False

def apply_dark_theme(widget):
    if not is_dark_mode():
        return
    
    css_provider = Gtk.CssProvider()
    css = b"""
    * {
        background-color: #2b2b2b;
        color: #e8e8e8;
    }
    entry {
        background-color: #3c3c3c;
        color: #ffffff;
        border: 1px solid #555555;
    }
    button {
        background-color: #404040;
        background-image: none;
        color: #ffffff;
        border: 1px solid #555555;
        border-radius: 3px;
    }
    button * {
        background-color: transparent;
        background-image: none;
        color: #ffffff;
        border: none;
    }
    button:hover {
        background-color: #505050;
        background-image: none;
    }
    button label {
        color: #ffffff;
    }
    label {
        color: #e8e8e8;
    }
    """
    css_provider.load_from_data(css)
    
    screen = widget.get_screen()
    style_context = widget.get_style_context()
    style_context.add_provider_for_screen(
        screen, css_provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )

def validate_price_input(text):
    if not text or text.lower() == "none" or text.strip() == "":
        return None
    try:
        value = float(text)
        if value <= 0:
            return False
        return value
    except ValueError:
        return False

def notify(title, msg):
    def _show():
        n = Notify.Notification.new(title, msg)
        n.show()
        subprocess.Popen(["play", SOUND_PATH])
        return False

    GLib.idle_add(_show)

def check_targets(symbol, price):
    tg = TARGETS.get(symbol)
    if not tg:
        return

    above, below = tg.get("above"), tg.get("below")

    if above is not None:
        if price >= above and not prices[symbol]["notified_above"]:
            notify(
                f"{symbol.upper()} Above Target!",
                f"Price crossed above {above}: {price}"
            )
            prices[symbol]["notified_above"] = True
        elif price < above:
            prices[symbol]["notified_above"] = False

    if below is not None:
        if price <= below and not prices[symbol]["notified_below"]:
            notify(
                f"{symbol.upper()} Below Target!",
                f"Price crossed below {below}: {price}"
            )
            prices[symbol]["notified_below"] = True
        elif price > below:
            prices[symbol]["notified_below"] = False

def format_label():
    parts = []
    for sym, data in prices.items():
        p = data["price"]
        if p is None:
            parts.append(f"{sym.upper()}: …")
            continue

        if data["color"] == "lime":
            emoji = "↑"
        elif data["color"] == "red":
            emoji = "↓"
        else:
            emoji = ""

        parts.append(f"{emoji} {sym.split("usdt")[0].upper()}: {p}")

    return " | ".join(parts)

def update_label():
    indicator.set_label(format_label(), "")
    return True

def handle_message(symbol, msg):
    j = json.loads(msg)
    price = float(j["c"])
    last = prices[symbol]["last"]

    if last is not None:
        if price > last:
            color = "lime"
        elif price < last:
            color = "red"
        else:
            color = "white"
    else:
        color = "white"

    prices[symbol]["price"] = price
    prices[symbol]["last"] = price
    prices[symbol]["color"] = color

    check_targets(symbol, price)

def ws_thread(symbol):
    url = f"wss://stream.binance.com:9443/ws/{symbol}@ticker"

    def on_message(ws, msg):
        handle_message(symbol, msg)

    def on_close(ws):
        print(f"[{symbol}] lost — reconnecting…")
        time.sleep(2)
        start_ws(symbol)

    ws = websocket.WebSocketApp(url, on_message=on_message, on_close=on_close)
    ws.run_forever()

def start_ws(symbol):
    t = threading.Thread(target=ws_thread, args=(symbol,))
    t.daemon = True
    t.start()

def configure_target(symbol):
    def _show_dialog():
        dialog = Gtk.Dialog(
            title=f"Configure {symbol.upper()} Targets",
            parent=None,
            flags=0
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK, Gtk.ResponseType.OK
        )
        
        apply_dark_theme(dialog)
        
        box = dialog.get_content_area()
        box.set_spacing(10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)
        
        current_price = prices[symbol]["price"]
        current_label = Gtk.Label(
            label=f"Current Price: {current_price if current_price else 'Loading...'}"
        )
        box.pack_start(current_label, False, False, 0)
        
        above_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        above_label = Gtk.Label(label="Alert when Above:")
        above_label.set_width_chars(15)
        above_label.set_xalign(0)
        above_entry = Gtk.Entry()
        current_above = TARGETS.get(symbol, {}).get("above")
        above_entry.set_text(str(current_above) if current_above is not None else "")
        above_entry.set_placeholder_text("None to disable")
        above_box.pack_start(above_label, False, False, 0)
        above_box.pack_start(above_entry, True, True, 0)
        box.pack_start(above_box, False, False, 0)
        
        below_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        below_label = Gtk.Label(label="Alert when Below:")
        below_label.set_width_chars(15)
        below_label.set_xalign(0)
        below_entry = Gtk.Entry()
        current_below = TARGETS.get(symbol, {}).get("below")
        below_entry.set_text(str(current_below) if current_below is not None else "")
        below_entry.set_placeholder_text("None to disable")
        below_box.pack_start(below_label, False, False, 0)
        below_box.pack_start(below_entry, True, True, 0)
        box.pack_start(below_box, False, False, 0)
        
        info_label = Gtk.Label(label="Enter price or leave empty to disable")
        info_label.set_markup("<i>Enter price or leave empty to disable</i>")
        box.pack_start(info_label, False, False, 5)
        
        dialog.show_all()
        
        response = dialog.run()
        
        if response == Gtk.ResponseType.OK:
            above_val = validate_price_input(above_entry.get_text())
            below_val = validate_price_input(below_entry.get_text())
            
            if above_val is False or below_val is False:
                error_dialog = Gtk.MessageDialog(
                    parent=dialog,
                    flags=0,
                    message_type=Gtk.MessageType.ERROR,
                    buttons=Gtk.ButtonsType.OK,
                    text="Invalid Input"
                )
                error_dialog.format_secondary_text(
                    "Please enter valid positive numbers or leave empty to disable."
                )
                apply_dark_theme(error_dialog)
                error_dialog.run()
                error_dialog.destroy()
            else:
                if symbol not in TARGETS:
                    TARGETS[symbol] = {}
                TARGETS[symbol]["above"] = above_val
                TARGETS[symbol]["below"] = below_val
                
                prices[symbol]["notified_above"] = False
                prices[symbol]["notified_below"] = False
                
                save_config()
                
                print(f"Updated {symbol}: above={above_val}, below={below_val}")
        
        dialog.destroy()
        return False
    
    GLib.idle_add(_show_dialog)

def show_current_targets(_):
    def _show_dialog():
        dialog = Gtk.Dialog(
            title="Current Price Targets",
            parent=None,
            flags=0
        )
        dialog.add_button(Gtk.STOCK_CLOSE, Gtk.ResponseType.CLOSE)
        dialog.set_default_size(400, 300)
        
        apply_dark_theme(dialog)
        
        box = dialog.get_content_area()
        box.set_spacing(10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)
        
        grid = Gtk.Grid()
        grid.set_column_spacing(15)
        grid.set_row_spacing(8)
        
        headers = ["Symbol", "Current Price", "Alert Above", "Alert Below"]
        for col, header in enumerate(headers):
            label = Gtk.Label()
            label.set_markup(f"<b>{header}</b>")
            label.set_xalign(0)
            grid.attach(label, col, 0, 1, 1)
        
        row = 1
        for sym in SYMBOLS:
            sym_label = Gtk.Label(label=sym.upper())
            sym_label.set_xalign(0)
            grid.attach(sym_label, 0, row, 1, 1)
            
            current_price = prices[sym]["price"]
            price_label = Gtk.Label(
                label=f"{current_price:.2f}" if current_price else "Loading..."
            )
            price_label.set_xalign(0)
            grid.attach(price_label, 1, row, 1, 1)
            
            above_target = TARGETS.get(sym, {}).get("above")
            above_label = Gtk.Label(
                label=str(above_target) if above_target is not None else "Disabled"
            )
            above_label.set_xalign(0)
            grid.attach(above_label, 2, row, 1, 1)
            
            below_target = TARGETS.get(sym, {}).get("below")
            below_label = Gtk.Label(
                label=str(below_target) if below_target is not None else "Disabled"
            )
            below_label.set_xalign(0)
            grid.attach(below_label, 3, row, 1, 1)
            
            row += 1
        
        box.pack_start(grid, True, True, 0)
        
        dialog.show_all()
        dialog.run()
        dialog.destroy()
        return False
    
    GLib.idle_add(_show_dialog)

def add_coin_dialog(_):
    def _show_dialog():
        dialog = Gtk.Dialog(
            title="Add Cryptocurrency",
            parent=None,
            flags=0
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_ADD, Gtk.ResponseType.OK
        )
        
        apply_dark_theme(dialog)
        
        box = dialog.get_content_area()
        box.set_spacing(10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10) 
        box.set_margin_bottom(10)
        
        label = Gtk.Label(label="Enter symbol (e.g., ethusdt, bnbusdt, solusdt):")
        label.set_xalign(0)
        box.pack_start(label, False, False, 0)
        
        entry = Gtk.Entry()
        entry.set_placeholder_text("Symbol in lowercase")
        box.pack_start(entry, False, False, 0)
        
        info_label = Gtk.Label()
        info_label.set_markup("<i>Symbol must end with 'usdt' and be lowercase</i>")
        info_label.set_xalign(0)
        box.pack_start(info_label, False, False, 5)
        
        dialog.show_all()
        
        response = dialog.run()
        
        if response == Gtk.ResponseType.OK:
            symbol = entry.get_text().strip().lower()
            
            if not symbol:
                show_error_dialog(dialog, "Empty Symbol", "Please enter a symbol name.")
            elif not symbol.endswith("usdt"):
                show_error_dialog(dialog, "Invalid Format", "Symbol must end with 'usdt' (e.g., ethusdt)")
            elif not symbol[:-4].isalpha():
                show_error_dialog(dialog, "Invalid Format", "Symbol must contain only letters before 'usdt'")
            elif symbol in SYMBOLS:
                show_error_dialog(dialog, "Already Exists", f"{symbol.upper()} is already being tracked.")
            else:
                SYMBOLS.append(symbol)
                init_price_tracking(symbol)
                start_ws(symbol)
                save_config()
                rebuild_menu()
                
                success_dialog = Gtk.MessageDialog(
                    parent=dialog,
                    flags=0,
                    message_type=Gtk.MessageType.INFO,
                    buttons=Gtk.ButtonsType.OK,
                    text="Success"
                )
                success_dialog.format_secondary_text(f"{symbol.upper()} added successfully!")
                apply_dark_theme(success_dialog)
                success_dialog.run()
                success_dialog.destroy()
        
        dialog.destroy()
        return False
    
    GLib.idle_add(_show_dialog)

def show_error_dialog(parent, title, message):
    error_dialog = Gtk.MessageDialog(
        parent=parent,
        flags=0,
        message_type=Gtk.MessageType.ERROR,
        buttons=Gtk.ButtonsType.OK,
        text=title
    )
    error_dialog.format_secondary_text(message)
    apply_dark_theme(error_dialog)
    error_dialog.run()
    error_dialog.destroy()

def remove_coin_dialog(_):
    def _show_dialog():
        if len(SYMBOLS) <= 1:
            error_dialog = Gtk.MessageDialog(
                parent=None,
                flags=0,
                message_type=Gtk.MessageType.WARNING,
                buttons=Gtk.ButtonsType.OK,
                text="Cannot Remove"
            )
            error_dialog.format_secondary_text(
                "You must have at least one coin tracked. Add more coins before removing."
            )
            apply_dark_theme(error_dialog)
            error_dialog.run()
            error_dialog.destroy()
            return False
        
        dialog = Gtk.Dialog(
            title="Remove Cryptocurrency",
            parent=None,
            flags=0
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_REMOVE, Gtk.ResponseType.OK
        )
        
        apply_dark_theme(dialog)
        
        box = dialog.get_content_area()
        box.set_spacing(10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)
        
        label = Gtk.Label(label="Select coin to remove:")
        label.set_xalign(0)
        box.pack_start(label, False, False, 0)
        
        combo = Gtk.ComboBoxText()
        for sym in SYMBOLS:
            combo.append_text(sym.upper())
        combo.set_active(0)
        box.pack_start(combo, False, False, 0)
        
        warning_label = Gtk.Label()
        warning_label.set_markup("<i>This will stop tracking the selected coin</i>")
        warning_label.set_xalign(0)
        box.pack_start(warning_label, False, False, 5)
        
        dialog.show_all()
        
        response = dialog.run()
        
        if response == Gtk.ResponseType.OK:
            selected_idx = combo.get_active()
            if selected_idx >= 0:
                symbol = SYMBOLS[selected_idx]
                
                confirm = Gtk.MessageDialog(
                    parent=dialog,
                    flags=0,
                    message_type=Gtk.MessageType.QUESTION,
                    buttons=Gtk.ButtonsType.YES_NO,
                    text="Confirm Removal"
                )
                confirm.format_secondary_text(
                    f"Are you sure you want to remove {symbol.upper()}?"
                )
                apply_dark_theme(confirm)
                confirm_response = confirm.run()
                confirm.destroy()
                
                if confirm_response == Gtk.ResponseType.YES:
                    SYMBOLS.remove(symbol)
                    if symbol in prices:
                        del prices[symbol]
                    if symbol in TARGETS:
                        del TARGETS[symbol]
                    save_config()
                    rebuild_menu()
                    
                    success_dialog = Gtk.MessageDialog(
                        parent=dialog,
                        flags=0,
                        message_type=Gtk.MessageType.INFO,
                        buttons=Gtk.ButtonsType.OK,
                        text="Success"
                    )
                    success_dialog.format_secondary_text(f"{symbol.upper()} removed successfully!")
                    apply_dark_theme(success_dialog)
                    success_dialog.run()
                    success_dialog.destroy()
        
        dialog.destroy()
        return False
    
    GLib.idle_add(_show_dialog)

def about_dialog(_):
    def _show_dialog():
        dialog = Gtk.Dialog(
            title="About",
            parent=None,
            flags=0
        )
        dialog.add_button(Gtk.STOCK_CLOSE, Gtk.ResponseType.CLOSE)
        dialog.set_default_size(400, 350)
        dialog.set_resizable(False)
        
        apply_dark_theme(dialog)
        
        box = dialog.get_content_area()
        box.set_spacing(15)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)
        
        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                ICON_PATH,
                96, 96,
                True
            )
            image = Gtk.Image.new_from_pixbuf(pixbuf)
            box.pack_start(image, False, False, 0)
        except Exception as e:
            print(f"Could not load icon: {e}")
        
        name_label = Gtk.Label()
        name_label.set_markup(f"<big><b>{APP_NAME}</b></big>")
        box.pack_start(name_label, False, False, 0)
        
        version_label = Gtk.Label(label=f"Version {APP_VERSION}")
        box.pack_start(version_label, False, False, 0)
        
        desc_label = Gtk.Label(label=APP_DESCRIPTION)
        desc_label.set_line_wrap(True)
        desc_label.set_max_width_chars(40)
        desc_label.set_justify(Gtk.Justification.CENTER)
        box.pack_start(desc_label, False, False, 5)
        
        dev_label = Gtk.Label()
        dev_label.set_markup(f"<b>Developer:</b> {APP_DEVELOPER}")
        box.pack_start(dev_label, False, False, 5)
        
        dialog.show_all()
        dialog.run()
        dialog.destroy()
        return False
    
    GLib.idle_add(_show_dialog)

def quit_app(_):
    Gtk.main_quit()

def rebuild_menu():
    menu = Gtk.Menu()
    
    show_targets_item = Gtk.MenuItem(label="Show Current Targets")
    show_targets_item.connect("activate", show_current_targets)
    menu.append(show_targets_item)
    
    add_coin_item = Gtk.MenuItem(label="Add Coin...")
    add_coin_item.connect("activate", add_coin_dialog)
    menu.append(add_coin_item)
    
    remove_coin_item = Gtk.MenuItem(label="Remove Coin...")
    remove_coin_item.connect("activate", remove_coin_dialog)
    menu.append(remove_coin_item)
    
    menu.append(Gtk.SeparatorMenuItem())
    
    configure_menu_item = Gtk.MenuItem(label="Configure Targets")
    configure_submenu = Gtk.Menu()
    
    for sym in SYMBOLS:
        sym_item = Gtk.MenuItem(label=sym.upper())
        sym_item.connect("activate", lambda _, s=sym: configure_target(s))
        configure_submenu.append(sym_item)
    
    configure_menu_item.set_submenu(configure_submenu)
    menu.append(configure_menu_item)
    
    menu.append(Gtk.SeparatorMenuItem())
    
    about_item = Gtk.MenuItem(label="About")
    about_item.connect("activate", about_dialog)
    menu.append(about_item)
    
    quit_item = Gtk.MenuItem(label="Quit")
    quit_item.connect("activate", quit_app)
    menu.append(quit_item)
    
    menu.show_all()
    indicator.set_menu(menu)

rebuild_menu()

for s in SYMBOLS:
    start_ws(s)

GLib.timeout_add(200, update_label)
Gtk.main()
