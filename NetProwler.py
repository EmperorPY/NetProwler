
import customtkinter as ctk
import subprocess

ctk.set_appearance_mode("dark")


def disconnect():
    try:
        subprocess.run(
            ["netsh", "wlan", "disconnect"],
            capture_output=True, text=True, check=True
        )
        refresh()
        error_label.configure(text="Successfully Untethered", text_color="green")
    except subprocess.CalledProcessError:
        error_label.configure(text="Error disconnecting WiFi", text_color="red")


def auto_update():
    refresh()
    root.after(3000, auto_update)


def refresh():
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True, text=True, timeout=5
        )

        for line in result.stdout.splitlines():
            line = line.strip()

            if line.startswith("SSID") and "BSSID" not in line:
                ssid_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("State"):
                state_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Signal"):
                signal_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Band"):
                band_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Channel"):
                channel_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Radio type"):
                radio_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Authentication"):
                auth_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Cipher"):
                cipher_value.configure(text=line.split(":", 1)[1].strip())
            elif line.startswith("Receive rate"):
                value = line.split(":", 1)[1].strip()
                speed = float(value.split()[0])
                color = "darkred" if speed <= 100 else "orange" if speed <= 299 else "green" if speed <= 999 else "cyan"
                rx_value.configure(text=value, text_color=color)
            elif line.startswith("Transmit rate"):
                value = line.split(":", 1)[1].strip()
                speed = float(value.split()[0])
                color = "darkred" if speed <= 100 else "orange" if speed <= 299 else "green" if speed <= 999 else "cyan"
                tx_value.configure(text=value, text_color=color)

    except (subprocess.SubprocessError, ValueError, IndexError):
        error_label.configure(text="Error refreshing WiFi", text_color="red")


# ---------------- BUILD THE WINDOW ----------------

root = ctk.CTk()
root.title("NetProwler")
root.geometry("1100x750")

root.grid_rowconfigure(2, weight=1)
root.grid_columnconfigure(0, weight=1)


# ---------------- TITLE BAR ----------------

title_frame = ctk.CTkFrame(root, corner_radius=15)
title_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=5)

ctk.CTkLabel(
    title_frame,
    text="NETPROWLER",
    font=("Arial", 32, "bold"),
    text_color="white"
).pack(pady=(6, 0))

ctk.CTkLabel(
    title_frame,
    text="Live WiFi status straight from your adapter",
    font=("Arial", 12),
    text_color="lightgrey"
).pack(pady=(0, 6))


# ---------------- REFRESH BAR ----------------

refresh_frame = ctk.CTkFrame(root, corner_radius=15)
refresh_frame.grid(row=1, column=0, pady=4, padx=12, sticky="ew")

refresh_button = ctk.CTkButton(
    refresh_frame,
    text="Manual Refresh",
    command=refresh,
    font=("Arial", 12, "bold"),
    width=130,
    height=32,
    fg_color="darkgrey",
    hover_color="lightgrey",
    text_color="black",
    corner_radius=8
)
refresh_button.pack(side="left", padx=5, pady=6)

wifi_entry = ctk.CTkEntry(
    refresh_frame,
    placeholder_text="WiFi Name",
    font=("Arial", 12),
    width=180,
    height=32,
    fg_color="lightgrey",
    text_color="black",
    corner_radius=8
)
wifi_entry.pack(side="left", padx=5)

interface_entry = ctk.CTkEntry(
    refresh_frame,
    placeholder_text="Interface",
    font=("Arial", 12),
    width=150,
    height=32,
    fg_color="lightgrey",
    text_color="black",
    corner_radius=8
)
interface_entry.pack(side="left", padx=5)


def connect():
    wifi_name = wifi_entry.get().strip()
    interface_name = interface_entry.get().strip()

    if not wifi_name or not interface_name:
        error_label.configure(
            text="Please enter WiFi name and interface.",
            text_color="red"
        )
        return

    try:
        subprocess.run(
            ["netsh", "wlan", "connect",
             "name=" + wifi_name,
             "interface=" + interface_name],
            capture_output=True,
            text=True,
            check=True
        )
        error_label.configure(text="Request Successful", text_color="green")
        refresh()

    except subprocess.CalledProcessError:
        error_label.configure(text="Error connecting WiFi", text_color="red")


connect_button = ctk.CTkButton(
    refresh_frame,
    text="Connect",
    command=connect,
    font=("Arial", 12, "bold"),
    width=110,
    height=32,
    fg_color="darkgrey",
    hover_color="lightgrey",
    text_color="black",
    corner_radius=8
)
connect_button.pack(side="left", padx=5)

disconnect_button = ctk.CTkButton(
    refresh_frame,
    text="Disconnect",
    command=disconnect,
    font=("Arial", 12, "bold"),
    width=110,
    height=32,
    fg_color="darkgrey",
    hover_color="lightgrey",
    text_color="black",
    corner_radius=8
)
disconnect_button.pack(side="left", padx=5)

error_label = ctk.CTkLabel(refresh_frame, text="", text_color="red")
error_label.pack(side="left", padx=5)


# ---------------- CARDS AREA ----------------

cards_frame = ctk.CTkFrame(root, fg_color="transparent")
cards_frame.grid(row=2, column=0, sticky="nsew", padx=12, pady=8)

for c in range(3):
    cards_frame.grid_columnconfigure(c, weight=1)

for r in range(4):
    cards_frame.grid_rowconfigure(r, weight=1)


def make_card(parent, title, emoji):
    card = ctk.CTkFrame(parent, corner_radius=15)

    ctk.CTkLabel(
        card,
        text=f"{emoji} {title}",
        font=("Arial", 13, "bold"),
        text_color="lightgrey"
    ).pack(pady=(8, 3))

    value = ctk.CTkLabel(
        card,
        text="—",
        font=("Arial", 21, "bold"),
        text_color="white"
    )
    value.pack(pady=(0, 8), expand=True)

    return card, value


# ---------------- NETWORK BANNER ----------------

network_card = ctk.CTkFrame(cards_frame, corner_radius=15)
network_card.grid(row=0, column=0, columnspan=3, sticky="nsew", padx=5, pady=4)

ssid_value = ctk.CTkLabel(
    network_card,
    text="Searching…",
    font=("Arial", 22, "bold"),
    text_color="white"
)
ssid_value.pack(pady=(8, 3))

state_value = ctk.CTkLabel(
    network_card,
    text="",
    font=("Arial", 14),
    text_color="lightgrey"
)
state_value.pack(pady=(0, 8))


# ---------------- WIFI CARDS ----------------

signal_card, signal_value = make_card(cards_frame, "Signal", "📶")
signal_card.grid(row=1, column=0, sticky="nsew", padx=5, pady=4)

band_card, band_value = make_card(cards_frame, "Band", "📡")
band_card.grid(row=1, column=1, sticky="nsew", padx=5, pady=4)

channel_card, channel_value = make_card(cards_frame, "Channel", "🎯")
channel_card.grid(row=1, column=2, sticky="nsew", padx=5, pady=4)

radio_card, radio_value = make_card(cards_frame, "Radio type", "📻")
radio_card.grid(row=2, column=0, sticky="nsew", padx=5, pady=4)

auth_card, auth_value = make_card(cards_frame, "Authentication", "🔒")
auth_card.grid(row=2, column=1, sticky="nsew", padx=5, pady=4)

cipher_card, cipher_value = make_card(cards_frame, "Cipher", "🔑")
cipher_card.grid(row=2, column=2, sticky="nsew", padx=5, pady=4)

rx_card, rx_value = make_card(cards_frame, "Receive rate", "⬇️")
rx_card.grid(row=3, column=0, sticky="nsew", padx=5, pady=4)

tx_card, tx_value = make_card(cards_frame, "Transmit rate", "⬆️")
tx_card.grid(row=3, column=1, columnspan=2, sticky="nsew", padx=5, pady=4)


# ---------------- START ----------------

auto_update()
root.mainloop()
