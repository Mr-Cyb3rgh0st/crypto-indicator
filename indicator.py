#!/usr/bin/env python3

import gi
gi.require_version("AppIndicator3", "0.1")
from gi.repository import AppIndicator3, Gtk, GLib

import websocket
import json
import threading
import time

SYMBOLS = ["btcusdt", "solusdt"]
LABEL_REFRESH_INTERVAL = 0.2

prices = {symbol: {"price": None, "color": "white", "last": None} for symbol in SYMBOLS}

indicator = AppIndicator3.Indicator.new(
    "crypto-full",
    "",
    AppIndicator3.IndicatorCategory.APPLICATION_STATUS
)
indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)

def format_label():
    parts = []
    for sym, data in prices.items():
        p = data["price"]
        if p is None:
            parts.append(f"{sym.upper()}")
            continue

        if data["color"] == "lime":
            arrow = "↑"
        elif data["color"] == "red":
            arrow = "↓"
        else:
            arrow = ""

        parts.append(f"{arrow} {sym.split("usdt")[0].upper()}: {p}")

    return " | ".join(parts)




# ---------- Update Indicator UI ----------
def update_label():
    text = format_label()
    indicator.set_label(text, "")
    indicator.set_title(text)
    return True

def handle_message(symbol, msg):
    data = json.loads(msg)

    price = float(data['c'])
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
    prices[symbol]["color"] = color
    prices[symbol]["last"] = price


# ---------- WebSocket Thread ----------
def ws_thread(symbol):
    url = f"wss://stream.binance.com:9443/ws/{symbol}@ticker"

    def on_message(ws, msg):
        handle_message(symbol, msg)

    def on_error(ws, err):
        print(f"[ERROR] {symbol}: {err}")

    def on_close(ws):
        print(f"[CLOSED] Reconnecting {symbol} in 3s...")
        time.sleep(3)
        start_ws(symbol)

    ws = websocket.WebSocketApp(url, on_message=on_message, on_close=on_close, on_error=on_error)
    ws.run_forever()


def start_ws(symbol):
    t = threading.Thread(target=ws_thread, args=(symbol,))
    t.daemon = True
    t.start()


def quit_app(_):
    Gtk.main_quit()

menu = Gtk.Menu()
quit_item = Gtk.MenuItem(label="Quit")
quit_item.connect("activate", quit_app)
menu.append(quit_item)
menu.show_all()

indicator.set_menu(menu)

for sym in SYMBOLS:
    start_ws(sym)

GLib.timeout_add(int(LABEL_REFRESH_INTERVAL * 1000), update_label)

Gtk.main()
