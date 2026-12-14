import customtkinter as ctk
import subprocess
import threading
from tkinter import messagebox

ctk.set_appearance_mode("dark")


def get_ssids():
    out = subprocess.check_output(["netsh", "wlan", "show", "networks"], text=True)
    ssids = [line.split(":", 1)[1].strip() for line in out.splitlines() if line.strip().startswith("SSID")]
    return [s for s in ssids if s] or ["No networks"]


def select_wifi(choice):
    wifi_entry.delete(0, "end")
    wifi_entry.insert(0, choice)
    network_dropdown.set("Nearby Networks")


def disconnect():
    try:
        subprocess.run(["netsh", "wlan", "disconnect"], capture_output=True, text=True, check=True)
        refresh()
        error_label.configure(text="Untethered", text_color="#10b981")
    except subprocess.CalledProcessError:
        error_label.configure(text="Error disconnecting", text_color="#ef4444")
        messagebox.showerror("Error", "Failed to disconnect from WiFi please try again")


def connect():
    wifi_name = wifi_entry.get().strip()
    interface_name = interface_entry.get().strip()
    if not wifi_name or not interface_name:
        error_label.configure(text="Enter WiFi & interface", text_color="#ef4444")
        return

    try:
        subprocess.run(
            ["netsh", "wlan", "connect", "name=" + wifi_name, "interface=" + interface_name],
            capture_output=True, text=True, check=True
        )
        error_label.configure(text="Connected!", text_color="#10b981")
        refresh()
    except subprocess.CalledProcessError:
        error_label.configure(text="Error connecting", text_color="#ef4444")
        messagebox.showwarning("Warning", "Check your WiFi name and interface name - NOTE you can only connect to networks that are already saved in your system")


def auto_update():
    threading.Thread(target=refresh, daemon=True).start()
    root.after(2000, auto_update)  # Changed 500 -> 2000 so netsh calls don't pile up


def refresh():
    try:
        result = subprocess.run(["netsh", "wlan", "show", "interfaces"], capture_output=True, text=True, timeout=5)
        for line in result.stdout.splitlines():
            line = line.strip()
            if line.startswith("Name"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: interface_entry.insert(0, v) if not interface_entry.get() else None)
            elif line.startswith("SSID") and "BSSID" not in line:
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: ssid_value.configure(text=v))
            elif line.startswith("State"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: state_value.configure(text=v))
                if val.lower() == "disconnected":  # Clear old stats when disconnected
                    root.after(0, lambda: [
                        ssid_value.configure(text="Not Connected"),
                        signal_value.configure(text="—"),
                        band_value.configure(text="—"),
                        channel_value.configure(text="—"),
                        radio_value.configure(text="—"),
                        auth_value.configure(text="—"),
                        cipher_value.configure(text="—"),
                        rx_value.configure(text="—", text_color="white"),
                        tx_value.configure(text="—", text_color="white"),
                    ])
            elif line.startswith("Signal"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: signal_value.configure(text=v))
            elif line.startswith("Band"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: band_value.configure(text=v))
            elif line.startswith("Channel"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: channel_value.configure(text=v))
            elif line.startswith("Radio type"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: radio_value.configure(text=v))
            elif line.startswith("Authentication"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: auth_value.configure(text=v))
            elif line.startswith("Cipher"):
                val = line.split(":", 1)[1].strip()
                root.after(0, lambda v=val: cipher_value.configure(text=v))
            elif line.startswith("Receive rate"):
                val = line.split(":", 1)[1].strip()
                speed = float(val.split()[0])
                color = "#ef4444" if speed <= 100 else "#f59e0b" if speed <= 299 else "#10b981" if speed <= 999 else "#38bdf8"
                root.after(0, lambda v=val, c=color: rx_value.configure(text=v, text_color=c))
            elif line.startswith("Transmit rate"):
                val = line.split(":", 1)[1].strip()
                speed = float(val.split()[0])
                color = "#ef4444" if speed <= 100 else "#f59e0b" if speed <= 299 else "#10b981" if speed <= 999 else "#38bdf8"
                root.after(0, lambda v=val, c=color: tx_value.configure(text=v, text_color=c))

        ssids = get_ssids()
        root.after(0, lambda s=ssids: network_dropdown.configure(values=s) if s != network_dropdown.cget("values") else None)
    except (subprocess.SubprocessError, ValueError, IndexError):
        root.after(0, lambda: error_label.configure(text="Error refreshing", text_color="#ef4444"))


# ---------------- BUILD THE WINDOW ----------------
root = ctk.CTk()
root.title("NetProwler")
root.geometry("910x750+0+0")
root.grid_rowconfigure(2, weight=1)
root.grid_columnconfigure(0, weight=1)

# ---------------- TITLE BAR ----------------
title_frame = ctk.CTkFrame(root, corner_radius=12)
title_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(12, 5))
ctk.CTkLabel(title_frame, text="NETPROWLER", font=("Segoe UI", 28, "bold")).pack(pady=(8, 0))
ctk.CTkLabel(title_frame, text="Live WiFi status straight from your adapter", font=("Segoe UI", 12), text_color="gray").pack(pady=(0, 8))

# ---------------- REFRESH BAR ----------------
refresh_frame = ctk.CTkFrame(root, corner_radius=12)
refresh_frame.grid(row=1, column=0, pady=5, padx=15, sticky="ew")

network_dropdown = ctk.CTkOptionMenu(
    refresh_frame, values=get_ssids(), command=select_wifi, width=180, height=32, fg_color="#2b2b2b", button_color="#3b3b3b"
)
network_dropdown.pack(side="left", padx=(10, 5), pady=8)
network_dropdown.set("Nearby Networks")

wifi_entry = ctk.CTkEntry(refresh_frame, placeholder_text="WiFi Name", width=180, height=32)
wifi_entry.pack(side="left", padx=5)

interface_entry = ctk.CTkEntry(refresh_frame, placeholder_text="Interface", width=130, height=32)
interface_entry.pack(side="left", padx=5)

connect_button = ctk.CTkButton(refresh_frame, text="Connect", command=connect, width=100, height=32, fg_color="#10b981", hover_color="#059669", text_color="black", font=("Segoe UI", 12, "bold"))
connect_button.pack(side="left", padx=5)

disconnect_button = ctk.CTkButton(refresh_frame, text="Disconnect", command=disconnect, width=100, height=32, fg_color="#ef4444", hover_color="#dc2626", font=("Segoe UI", 12, "bold"))
disconnect_button.pack(side="left", padx=5)

error_label = ctk.CTkLabel(refresh_frame, text=" Status: Operational", font=("Segoe UI", 12))
error_label.pack(side="left", padx=10)

# ---------------- CARDS AREA ----------------
cards_frame = ctk.CTkFrame(root, fg_color="transparent")
cards_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(5, 12))
for c in range(3):
    cards_frame.grid_columnconfigure(c, weight=1)
for r in range(4):
    cards_frame.grid_rowconfigure(r, weight=1)


def make_card(parent, title, emoji):
    card = ctk.CTkFrame(parent, corner_radius=12)
    ctk.CTkLabel(card, text=f"{emoji} {title}", font=("Segoe UI", 13, "bold"), text_color="gray").pack(pady=(10, 2))
    value = ctk.CTkLabel(card, text="—", font=("Segoe UI", 22, "bold"))
    value.pack(pady=(0, 10), expand=True)
    return card, value


# ---------------- NETWORK BANNER ----------------
network_card = ctk.CTkFrame(cards_frame, corner_radius=12)
network_card.grid(row=0, column=0, columnspan=3, sticky="nsew", padx=5, pady=5)
ssid_value = ctk.CTkLabel(network_card, text="Searching…", font=("Segoe UI", 24, "bold"))
ssid_value.pack(pady=(10, 2))
state_value = ctk.CTkLabel(network_card, text="", font=("Segoe UI", 14), text_color="gray")
state_value.pack(pady=(0, 10))
manual_refresh_button = ctk.CTkButton(network_card, text="Manual Refresh", command=refresh, width=120, height=52, fg_color="#2b2b2b", hover_color="#3b3b3b", border_width=1, border_color="#555")
manual_refresh_button.pack(pady=(10, 30), side="bottom")

# ---------------- WIFI CARDS ----------------
signal_card, signal_value = make_card(cards_frame, "Signal", "📶")
signal_card.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

band_card, band_value = make_card(cards_frame, "Band", "📡")
band_card.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

channel_card, channel_value = make_card(cards_frame, "Channel", "🎯")
channel_card.grid(row=1, column=2, sticky="nsew", padx=5, pady=5)

radio_card, radio_value = make_card(cards_frame, "Radio type", "📻")
radio_card.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)

auth_card, auth_value = make_card(cards_frame, "Authentication", "🔒")
auth_card.grid(row=2, column=1, sticky="nsew", padx=5, pady=5)

cipher_card, cipher_value = make_card(cards_frame, "Cipher", "🔑")
cipher_card.grid(row=2, column=2, sticky="nsew", padx=5, pady=5)

rx_card, rx_value = make_card(cards_frame, "Receive rate", "⬇️")
rx_card.grid(row=3, column=0, sticky="nsew", padx=5, pady=5)

tx_card, tx_value = make_card(cards_frame, "Transmit rate", "⬆️")
tx_card.grid(row=3, column=1, columnspan=2, sticky="nsew", padx=5, pady=5)

# ---------------- START ----------------
auto_update()
root.mainloop()
