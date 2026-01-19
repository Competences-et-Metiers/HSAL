import os
import subprocess
import sys
import shutil
import tkinter as tk
from tkinter import messagebox


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
EXE_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else SCRIPT_DIR
STARTUP_DIR = os.path.join(
    os.environ.get("APPDATA", ""),
    r"Microsoft\Windows\Start Menu\Programs\Startup",
)
SHORTCUT_NAME = "HubSpot_AutoLogin.lnk"
SHORTCUT_PATH = os.path.join(STARTUP_DIR, SHORTCUT_NAME)

LOCALAPPDATA = os.environ.get("LOCALAPPDATA", "")
FALLBACK_APP_DIR = os.path.join(LOCALAPPDATA, "HubSpot AutoLogin") if LOCALAPPDATA else EXE_DIR

REQUIRED_FILES = [
    "autorun.bat",
    "autorun_hidden.vbs",
    "hubspot_tray.py",
    "hubspot_login.py",
    "totp_generator.py",
    "encrypt_secret.py",
    ".env",
    "totp_secret.enc",
]


def resource_dir() -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return SCRIPT_DIR


def app_dir() -> str:
    exe_has_files = os.path.isfile(os.path.join(EXE_DIR, "autorun.bat"))
    return EXE_DIR if exe_has_files else FALLBACK_APP_DIR


def ensure_app_files(target_dir: str) -> bool:
    src_dir = resource_dir()
    os.makedirs(target_dir, exist_ok=True)

    for name in REQUIRED_FILES:
        src = os.path.join(src_dir, name)
        dst = os.path.join(target_dir, name)
        if os.path.isfile(dst):
            continue
        if not os.path.isfile(src):
            return False
        try:
            shutil.copyfile(src, dst)
        except Exception:
            return False
    return True


def startup_enabled() -> bool:
    return os.path.isfile(SHORTCUT_PATH)


def update_status(label: tk.Label) -> None:
    if startup_enabled():
        label.config(text="Startup status: ENABLED", fg="#0a7d00")
    else:
        label.config(text="Startup status: DISABLED", fg="#b00020")


def create_shortcut(status_label: tk.Label, log_label: tk.Label) -> None:
    target_dir = app_dir()
    if not ensure_app_files(target_dir):
        messagebox.showerror(
            "Missing file",
            f"Cannot prepare app files in:\n{target_dir}",
        )
        return

    vbs_path = os.path.join(target_dir, "autorun_hidden.vbs")

    cmd = [
        "powershell",
        "-NoProfile",
        "-Command",
        (
            "$WshShell = New-Object -ComObject WScript.Shell; "
            f"$Shortcut = $WshShell.CreateShortcut('{SHORTCUT_PATH}'); "
            f"$Shortcut.TargetPath = '{vbs_path}'; "
            f"$Shortcut.WorkingDirectory = '{target_dir}'; "
            "$Shortcut.Description = 'HubSpot AutoLogin au demarrage'; "
            "$Shortcut.Save()"
        ),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        log_label.config(text="Failed to enable startup (PowerShell error).")
        messagebox.showerror(
            "Enable failed",
            (result.stderr or result.stdout or "Unknown PowerShell error").strip(),
        )
        return

    update_status(status_label)
    log_label.config(text=f"Enabled startup via {SHORTCUT_NAME}.")


def remove_shortcut(status_label: tk.Label, log_label: tk.Label) -> None:
    try:
        if os.path.isfile(SHORTCUT_PATH):
            os.remove(SHORTCUT_PATH)
    except Exception as exc:
        log_label.config(text="Failed to disable startup.")
        messagebox.showerror("Disable failed", str(exc))
        return

    update_status(status_label)
    log_label.config(text="Disabled startup (shortcut removed).")


def open_startup_folder(log_label: tk.Label) -> None:
    if not os.path.isdir(STARTUP_DIR):
        messagebox.showerror("Missing folder", f"Startup folder not found:\n{STARTUP_DIR}")
        return
    subprocess.run(["explorer", STARTUP_DIR], check=False)
    log_label.config(text="Opened Startup folder.")


def build_ui() -> tk.Tk:
    root = tk.Tk()
    root.title("HubSpot AutoLogin - Startup Control")
    root.geometry("420x240")
    root.resizable(False, False)

    header = tk.Label(root, text="HubSpot AutoLogin", font=("Segoe UI", 14, "bold"))
    header.pack(pady=(16, 6))

    status_label = tk.Label(root, text="", font=("Segoe UI", 11))
    status_label.pack(pady=(0, 10))

    button_frame = tk.Frame(root)
    button_frame.pack(pady=6)

    enable_btn = tk.Button(
        button_frame,
        text="Enable startup",
        width=16,
        command=lambda: create_shortcut(status_label, log_label),
    )
    enable_btn.grid(row=0, column=0, padx=6, pady=4)

    disable_btn = tk.Button(
        button_frame,
        text="Disable startup",
        width=16,
        command=lambda: remove_shortcut(status_label, log_label),
    )
    disable_btn.grid(row=0, column=1, padx=6, pady=4)

    open_btn = tk.Button(
        button_frame,
        text="Open Startup folder",
        width=34,
        command=lambda: open_startup_folder(log_label),
    )
    open_btn.grid(row=1, column=0, columnspan=2, padx=6, pady=6)

    refresh_btn = tk.Button(
        root,
        text="Refresh status",
        width=20,
        command=lambda: update_status(status_label),
    )
    refresh_btn.pack(pady=(4, 6))

    log_label = tk.Label(root, text="", font=("Segoe UI", 9))
    log_label.pack(pady=(2, 6))

    update_status(status_label)
    return root


if __name__ == "__main__":
    app = build_ui()
    app.mainloop()
