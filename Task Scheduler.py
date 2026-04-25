import json
import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox, simpledialog
import threading
import time
from datetime import datetime, timedelta
import platform
import ast
import operator as op
from zoneinfo import ZoneInfo
import base64
import random
import uuid
import urllib.parse
import re
import math
import hashlib
import html
import calendar
import textwrap

def _hide_console_window():
    if platform.system() != "Windows":
        return
    try:
        import ctypes
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 0)  # SW_HIDE = 0
    except Exception:
        pass

_hide_console_window()

def is_dark_mode():
    if platform.system() == 'Windows':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize') as key:
                value, _ = winreg.QueryValueEx(key, 'AppsUseLightTheme')
                return value == 0
        except Exception:
            return False
    return False

def themed_message(parent, title, message, *, kind="info", dark=False):
    bg = '#23272e' if dark else '#f0f0f0'
    fg = '#f0f0f0' if dark else '#23272e'
    btn_bg = '#444b57' if dark else '#e0e0e0'
    btn_fg = fg
    border = '#2c313a' if dark else '#d0d0d0'

    if parent is None:
        parent = tk._default_root
    owner = parent.winfo_toplevel() if parent is not None else None

    win = tk.Toplevel(owner)
    win.title(title)
    win.configure(bg=bg)
    win.resizable(False, False)
    if owner is not None:
        win.transient(owner)

    container = tk.Frame(win, bg=bg, highlightbackground=border, highlightthickness=1)
    container.pack(padx=12, pady=12, fill="both", expand=True)

    icon_text = {"info": "i", "warning": "!", "error": "×"}.get(kind, "i")
    icon_color = {"info": "#5aa9ff", "warning": "#ffcc66", "error": "#ff6b6b"}.get(kind, fg)

    top = tk.Frame(container, bg=bg)
    top.pack(fill="x")

    icon = tk.Label(top, text=icon_text, bg=bg, fg=icon_color, font=("Segoe UI", 18, "bold"))
    icon.grid(row=0, column=0, padx=(0, 10), sticky="n")

    msg = tk.Label(
        top,
        text=message,
        bg=bg,
        fg=fg,
        justify="left",
        wraplength=420,
        font=("Segoe UI", 10),
    )
    msg.grid(row=0, column=1, sticky="w")

    btn_row = tk.Frame(container, bg=bg)
    btn_row.pack(fill="x", pady=(12, 0))

    result = {"value": None}

    def close(v=None):
        result["value"] = v
        win.destroy()

    ok_btn = tk.Button(
        btn_row,
        text="OK",
        command=lambda: close(True),
        bg=btn_bg,
        fg=btn_fg,
        activebackground=btn_bg,
        activeforeground=btn_fg,
    )
    ok_btn.pack(side="right")

    win.bind("<Return>", lambda _e: close(True))
    win.bind("<Escape>", lambda _e: close(False))

    win.update_idletasks()
    try:
        anchor = owner if owner is not None else parent
        px = anchor.winfo_rootx() + (anchor.winfo_width() // 2) - (win.winfo_width() // 2)
        py = anchor.winfo_rooty() + (anchor.winfo_height() // 2) - (win.winfo_height() // 2)
        win.geometry(f"+{max(px, 0)}+{max(py, 0)}")
    except Exception:
        pass

    win.grab_set()
    ok_btn.focus_set()
    win.wait_window()
    return result["value"]

def themed_confirm(parent, title, message, *, dark=False):
    bg = '#23272e' if dark else '#f0f0f0'
    fg = '#f0f0f0' if dark else '#23272e'
    btn_bg = '#444b57' if dark else '#e0e0e0'
    btn_fg = fg
    border = '#2c313a' if dark else '#d0d0d0'

    if parent is None:
        parent = tk._default_root
    owner = parent.winfo_toplevel() if parent is not None else None

    win = tk.Toplevel(owner)
    win.title(title)
    win.configure(bg=bg)
    win.resizable(False, False)
    if owner is not None:
        win.transient(owner)

    container = tk.Frame(win, bg=bg, highlightbackground=border, highlightthickness=1)
    container.pack(padx=12, pady=12, fill="both", expand=True)

    top = tk.Frame(container, bg=bg)
    top.pack(fill="x")

    icon = tk.Label(top, text="?", bg=bg, fg="#5aa9ff", font=("Segoe UI", 18, "bold"))
    icon.grid(row=0, column=0, padx=(0, 10), sticky="n")

    msg = tk.Label(
        top,
        text=message,
        bg=bg,
        fg=fg,
        justify="left",
        wraplength=420,
        font=("Segoe UI", 10),
    )
    msg.grid(row=0, column=1, sticky="w")

    btn_row = tk.Frame(container, bg=bg)
    btn_row.pack(fill="x", pady=(12, 0))

    result = {"value": False}

    def close(v):
        result["value"] = bool(v)
        win.destroy()

    yes_btn = tk.Button(
        btn_row,
        text="Yes",
        command=lambda: close(True),
        bg=btn_bg,
        fg=btn_fg,
        activebackground=btn_bg,
        activeforeground=btn_fg,
    )
    no_btn = tk.Button(
        btn_row,
        text="No",
        command=lambda: close(False),
        bg=btn_bg,
        fg=btn_fg,
        activebackground=btn_bg,
        activeforeground=btn_fg,
    )
    no_btn.pack(side="right")
    yes_btn.pack(side="right", padx=(0, 8))

    win.bind("<Return>", lambda _e: close(True))
    win.bind("<Escape>", lambda _e: close(False))

    win.update_idletasks()
    try:
        anchor = owner if owner is not None else parent
        px = anchor.winfo_rootx() + (anchor.winfo_width() // 2) - (win.winfo_width() // 2)
        py = anchor.winfo_rooty() + (anchor.winfo_height() // 2) - (win.winfo_height() // 2)
        win.geometry(f"+{max(px, 0)}+{max(py, 0)}")
    except Exception:
        pass

    win.grab_set()
    yes_btn.focus_set()
    win.wait_window()
    return result["value"]

def themed_prompt(parent, title, message, *, dark=False, initial_value="", width=18):
    bg = '#23272e' if dark else '#f0f0f0'
    fg = '#f0f0f0' if dark else '#23272e'
    entry_bg = '#2c313a' if dark else '#ffffff'
    entry_fg = fg
    btn_bg = '#444b57' if dark else '#e0e0e0'
    btn_fg = fg
    border = '#2c313a' if dark else '#d0d0d0'

    if parent is None:
        parent = tk._default_root
    owner = parent.winfo_toplevel() if parent is not None else None

    win = tk.Toplevel(owner)
    win.title(title)
    win.configure(bg=bg)
    win.resizable(False, False)
    if owner is not None:
        win.transient(owner)

    container = tk.Frame(win, bg=bg, highlightbackground=border, highlightthickness=1)
    container.pack(padx=12, pady=12, fill="both", expand=True)

    tk.Label(container, text=message, bg=bg, fg=fg, justify="left", wraplength=420, font=("Segoe UI", 10)).pack(anchor="w")

    val = tk.StringVar(value=str(initial_value) if initial_value is not None else "")
    entry = tk.Entry(container, width=width, textvariable=val, bg=entry_bg, fg=entry_fg, insertbackground=entry_fg)
    entry.pack(fill="x", pady=(10, 0))

    btn_row = tk.Frame(container, bg=bg)
    btn_row.pack(fill="x", pady=(12, 0))

    result = {"value": None}

    def close(v):
        result["value"] = v
        win.destroy()

    cancel_btn = tk.Button(btn_row, text="Cancel", command=lambda: close(None), bg=btn_bg, fg=btn_fg, activebackground=btn_bg, activeforeground=btn_fg)
    ok_btn = tk.Button(btn_row, text="OK", command=lambda: close(val.get()), bg=btn_bg, fg=btn_fg, activebackground=btn_bg, activeforeground=btn_fg)
    ok_btn.pack(side="right")
    cancel_btn.pack(side="right", padx=(0, 8))

    win.bind("<Return>", lambda _e: close(val.get()))
    win.bind("<Escape>", lambda _e: close(None))

    win.update_idletasks()
    try:
        anchor = owner if owner is not None else parent
        px = anchor.winfo_rootx() + (anchor.winfo_width() // 2) - (win.winfo_width() // 2)
        py = anchor.winfo_rooty() + (anchor.winfo_height() // 2) - (win.winfo_height() // 2)
        win.geometry(f"+{max(px, 0)}+{max(py, 0)}")
    except Exception:
        pass

    win.grab_set()
    entry.focus_set()
    entry.selection_range(0, tk.END)
    win.wait_window()
    return result["value"]

def pick_scheduled_datetime(parent, *, dark=False):
    # Imported here so the app can auto-install the dependency first.
    from tkcalendar import Calendar

    bg = '#23272e' if dark else '#f0f0f0'
    fg = '#f0f0f0' if dark else '#23272e'
    entry_bg = '#2c313a' if dark else '#ffffff'
    entry_fg = fg
    btn_bg = '#444b57' if dark else '#e0e0e0'
    btn_fg = fg
    border = '#2c313a' if dark else '#d0d0d0'

    if parent is None:
        parent = tk._default_root
    owner = parent.winfo_toplevel() if parent is not None else None

    win = tk.Toplevel(owner)
    win.title("Pick date & time")
    win.configure(bg=bg)
    win.resizable(False, False)
    if owner is not None:
        win.transient(owner)

    container = tk.Frame(win, bg=bg, highlightbackground=border, highlightthickness=1)
    container.pack(padx=12, pady=12, fill="both", expand=True)

    cal = Calendar(
        container,
        selectmode="day",
        date_pattern="y-mm-dd",
        background=bg,
        foreground=fg,
        bordercolor=border,
        headersbackground=bg,
        headersforeground=fg,
        normalbackground=entry_bg,
        normalforeground=entry_fg,
        weekendbackground=entry_bg,
        weekendforeground=entry_fg,
        othermonthbackground=bg,
        othermonthforeground="#8a8f98" if dark else "#808080",
        othermonthwebackground=bg,
        othermonthweforeground="#8a8f98" if dark else "#808080",
        selectbackground="#5aa9ff",
        selectforeground="#ffffff",
    )
    cal.pack()

    time_row = tk.Frame(container, bg=bg)
    time_row.pack(fill="x", pady=(10, 0))

    tk.Label(time_row, text="Time (HH:MM)", bg=bg, fg=fg, font=("Segoe UI", 10)).pack(side="left")
    time_var = tk.StringVar(value=datetime.now().strftime("%H:%M"))
    time_entry = tk.Entry(time_row, width=8, textvariable=time_var, bg=entry_bg, fg=entry_fg, insertbackground=entry_fg)
    time_entry.pack(side="left", padx=(8, 0))

    btn_row = tk.Frame(container, bg=bg)
    btn_row.pack(fill="x", pady=(12, 0))

    result = {"value": None}

    def close(v=None):
        result["value"] = v
        win.destroy()

    def on_pick():
        date_str = cal.get_date()  # YYYY-MM-DD due to date_pattern
        t = time_var.get().strip()
        if not t:
            close(None)
            return
        try:
            dt = datetime.strptime(f"{date_str} {t}", "%Y-%m-%d %H:%M")
        except ValueError:
            themed_message(win, "Input Error", "Time must be in HH:MM (example: 09:30).", kind="warning", dark=dark)
            return
        close(dt.strftime("%Y-%m-%d %H:%M"))

    no_btn = tk.Button(btn_row, text="No schedule", command=lambda: close(None), bg=btn_bg, fg=btn_fg, activebackground=btn_bg, activeforeground=btn_fg)
    ok_btn = tk.Button(btn_row, text="Use this", command=on_pick, bg=btn_bg, fg=btn_fg, activebackground=btn_bg, activeforeground=btn_fg)
    ok_btn.pack(side="right")
    no_btn.pack(side="right", padx=(0, 8))

    win.bind("<Return>", lambda _e: on_pick())
    win.bind("<Escape>", lambda _e: close(None))

    win.update_idletasks()
    try:
        anchor = owner if owner is not None else parent
        px = anchor.winfo_rootx() + (anchor.winfo_width() // 2) - (win.winfo_width() // 2)
        py = anchor.winfo_rooty() + (anchor.winfo_height() // 2) - (win.winfo_height() // 2)
        win.geometry(f"+{max(px, 0)}+{max(py, 0)}")
    except Exception:
        pass

    win.grab_set()
    time_entry.focus_set()
    win.wait_window()
    return result["value"]

def ensure_package(pkg):
    try:
        __import__(pkg)
    except ImportError:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', pkg])

for pkg in ['pystray', 'Pillow', 'plyer', 'tkcalendar']:
    ensure_package(pkg)

import pystray
from PIL import Image, ImageDraw
try:
    from plyer import notification
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False

TASKS_FILE = 'tasks.json'
TASK_HISTORY_FILE = 'task_history.json'

DEFAULT_PAGE = 'Default'
DEFAULT_USER = 'Default User'

def _normalize_task(task):
    if not isinstance(task, dict):
        return None
    return {
        'description': task.get('description', ''),
        'done': bool(task.get('done', False)),
        'progress': int(task.get('progress', 0) or 0),
        'scheduled_time': task.get('scheduled_time'),
        'completed_at': task.get('completed_at'),
    }

def _timestamp_now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def _normalize_history_entry(entry):
    if not isinstance(entry, dict):
        return None
    action = str(entry.get("action", "")).strip().lower()
    if action not in {"created", "deleted"}:
        return None
    return {
        "action": action,
        "page": str(entry.get("page", DEFAULT_PAGE)).strip() or DEFAULT_PAGE,
        "description": entry.get("description", ""),
        "progress": int(entry.get("progress", 0) or 0),
        "scheduled_time": entry.get("scheduled_time"),
        "timestamp": entry.get("timestamp") or "Unknown",
    }

def _normalize_pages(pages):
    if not isinstance(pages, dict):
        return {DEFAULT_PAGE: []}
    normalized = {}
    for page, tasks in pages.items():
        page_name = str(page).strip() or DEFAULT_PAGE
        normalized[page_name] = []
        if isinstance(tasks, list):
            for task in tasks:
                normalized_task = _normalize_task(task)
                if normalized_task is not None:
                    normalized[page_name].append(normalized_task)
    if not normalized:
        normalized[DEFAULT_PAGE] = []
    return normalized

def load_all_users():
    if not os.path.exists(TASKS_FILE):
        return {DEFAULT_USER: {DEFAULT_PAGE: []}}
    with open(TASKS_FILE, 'r') as f:
        data = json.load(f)
        if isinstance(data, list):  # migrate oldest format
            return {DEFAULT_USER: {DEFAULT_PAGE: [_normalize_task(task) for task in data if _normalize_task(task) is not None]}}
        if isinstance(data, dict):
            # Old format: top-level page -> tasks
            if data and all(isinstance(v, list) for v in data.values()):
                return {DEFAULT_USER: _normalize_pages(data)}
            users = {}
            for user, pages in data.items():
                user_name = str(user).strip() or DEFAULT_USER
                users[user_name] = _normalize_pages(pages)
            if users:
                return users
        return {DEFAULT_USER: {DEFAULT_PAGE: []}}

def save_all_users(users):
    with open(TASKS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def load_task_history():
    if not os.path.exists(TASK_HISTORY_FILE):
        return {}
    with open(TASK_HISTORY_FILE, 'r') as f:
        data = json.load(f)
        if not isinstance(data, dict):
            return {}
        history = {}
        for user, entries in data.items():
            user_name = str(user).strip() or DEFAULT_USER
            history[user_name] = []
            if isinstance(entries, list):
                for entry in entries:
                    normalized_entry = _normalize_history_entry(entry)
                    if normalized_entry is not None:
                        history[user_name].append(normalized_entry)
        return history

def save_task_history(history):
    with open(TASK_HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

def delete_user_history(user):
    history = load_task_history()
    if user in history:
        del history[user]
        save_task_history(history)

def record_task_history(user, action, page, task):
    history = load_task_history()
    history.setdefault(user, []).append({
        "action": action,
        "page": page,
        "description": task.get("description", ""),
        "progress": int(task.get("progress", 0) or 0),
        "scheduled_time": task.get("scheduled_time"),
        "timestamp": _timestamp_now(),
    })
    history[user] = history[user][-100:]
    save_task_history(history)

def load_all_pages(user):
    users = load_all_users()
    return users.get(user, {DEFAULT_PAGE: []})

def save_all_pages(user, pages):
    users = load_all_users()
    users[user] = _normalize_pages(pages)
    save_all_users(users)

def ensure_user_exists(user):
    users = load_all_users()
    if user not in users:
        users[user] = {DEFAULT_PAGE: []}
        save_all_users(users)

def load_tasks(user, page):
    pages = load_all_pages(user)
    return pages.get(page, [])

def save_tasks(user, page, tasks):
    pages = load_all_pages(user)
    pages[page] = tasks
    save_all_pages(user, pages)

def add_task(user, page, description, progress=0, scheduled_time=None):
    tasks = load_tasks(user, page)
    new_task = {
        'description': description,
        'done': False,
        'progress': progress,
        'scheduled_time': scheduled_time,
        'completed_at': None,
    }
    tasks.append(new_task)
    save_tasks(user, page, tasks)
    record_task_history(user, "created", page, new_task)

def complete_task(user, page, index):
    tasks = load_tasks(user, page)
    if 0 <= index < len(tasks):
        tasks[index]['done'] = True
        tasks[index]['completed_at'] = _timestamp_now()
        save_tasks(user, page, tasks)
        return True
    return False

def refresh_listbox(listbox, user, page):
    listbox.delete(0, tk.END)
    tasks = load_tasks(user, page)
    for idx, task in enumerate(tasks, 1):
        status = '✓' if task['done'] else '✗'
        progress = task.get('progress', 0)
        sched = task.get('scheduled_time', None)
        sched_str = f" | At: {sched}" if sched else ""
        listbox.insert(tk.END, f"{idx}. [{status}] {task['description']} (Progress: {progress}%){sched_str}")

def add_task_gui(entry, listbox, user_var, page_var):
    desc = entry.get().strip()
    user = user_var.get()
    page = page_var.get()
    if desc:
        try:
            progress_str = themed_prompt(entry, "Task Progress", "Enter initial progress (0-100):", dark=is_dark_mode(), initial_value="0")
            progress = int(progress_str or 0)
            if not (0 <= progress <= 100):
                raise ValueError
        except (ValueError, TypeError):
            themed_message(entry, "Input Error", "Progress must be an integer between 0 and 100.", kind="warning", dark=is_dark_mode())
            return
        scheduled_time = pick_scheduled_datetime(entry, dark=is_dark_mode())
        add_task(user, page, desc, progress, scheduled_time)
        entry.delete(0, tk.END)
        refresh_listbox(listbox, user, page)
    else:
        themed_message(entry, "Input Error", "Task description cannot be empty.", kind="warning", dark=is_dark_mode())

def mark_done_gui(listbox, user_var, page_var):
    selection = listbox.curselection()
    user = user_var.get()
    page = page_var.get()
    if not selection:
        themed_message(listbox, "No selection", "Please select a task to mark as done.", kind="info", dark=is_dark_mode())
        return
    idx = selection[0]
    if complete_task(user, page, idx):
        refresh_listbox(listbox, user, page)
    else:
        themed_message(listbox, "Error", "Could not mark task as done.", kind="error", dark=is_dark_mode())

def delete_task(user, page, index):
    tasks = load_tasks(user, page)
    if 0 <= index < len(tasks):
        deleted_task = dict(tasks[index])
        del tasks[index]
        save_tasks(user, page, tasks)
        record_task_history(user, "deleted", page, deleted_task)
        return True
    return False

def delete_task_gui(listbox, user_var, page_var):
    selection = listbox.curselection()
    user = user_var.get()
    page = page_var.get()
    if not selection:
        themed_message(listbox, "No selection", "Please select a task to delete.", kind="info", dark=is_dark_mode())
        return
    idx = selection[0]
    tasks = load_tasks(user, page)
    if not (0 <= idx < len(tasks)):
        themed_message(listbox, "Error", "Could not delete task.", kind="error", dark=is_dark_mode())
        return

    task = tasks[idx]
    if not task.get("done", False):
        if not themed_confirm(listbox, "Delete Task", f"Delete this task?\n\n{task.get('description', '')}", dark=is_dark_mode()):
            return

    if delete_task(user, page, idx):
        refresh_listbox(listbox, user, page)
    else:
        themed_message(listbox, "Error", "Could not delete task.", kind="error", dark=is_dark_mode())

def update_progress_gui(listbox, user_var, page_var):
    selection = listbox.curselection()
    user = user_var.get()
    page = page_var.get()
    if not selection:
        themed_message(listbox, "No selection", "Please select a task to update progress.", kind="info", dark=is_dark_mode())
        return
    idx = selection[0]
    try:
        current = load_tasks(user, page)[idx].get("progress", 0)
        progress_str = themed_prompt(listbox, "Update Progress", "Enter new progress (0-100):", dark=is_dark_mode(), initial_value=str(current))
        progress = int(progress_str or 0)
        if not (0 <= progress <= 100):
            raise ValueError
    except (ValueError, TypeError):
        themed_message(listbox, "Input Error", "Progress must be an integer between 0 and 100.", kind="warning", dark=is_dark_mode())
        return
    tasks = load_tasks(user, page)
    tasks[idx]['progress'] = progress
    save_tasks(user, page, tasks)
    refresh_listbox(listbox, user, page)

def get_completed_tasks(user):
    completed = []
    pages = load_all_pages(user)
    for page, tasks in pages.items():
        for idx, task in enumerate(tasks, 1):
            if task.get("done"):
                completed.append({
                    "page": page,
                    "index": idx,
                    "description": task.get("description", ""),
                    "progress": task.get("progress", 0),
                    "scheduled_time": task.get("scheduled_time"),
                    "completed_at": task.get("completed_at") or "Unknown",
                })
    return completed

def _parse_history_timestamp(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M")
    except Exception:
        return datetime.min

def get_task_history(user):
    items = []

    for task in get_completed_tasks(user):
        items.append({
            "action": "completed",
            "page": task["page"],
            "description": task["description"],
            "progress": task["progress"],
            "scheduled_time": task.get("scheduled_time"),
            "timestamp": task["completed_at"],
        })

    history = load_task_history().get(user, [])
    for entry in history:
        items.append({
            "action": entry["action"],
            "page": entry["page"],
            "description": entry["description"],
            "progress": entry["progress"],
            "scheduled_time": entry.get("scheduled_time"),
            "timestamp": entry["timestamp"],
        })

    items.sort(key=lambda item: _parse_history_timestamp(item["timestamp"]), reverse=True)
    return items

def main():
    root = tk.Tk()
    root.title("Task Scheduler")
    root.resizable(False, False)
    try:
        icon_img = tk.PhotoImage(file=r'C:/Users/Daoud/AppData/Local/Temp/ai-chat-attachment-11288493905311354613.png')
        root.iconphoto(True, icon_img)
    except Exception:
        pass

    def theme_colors(dark):
        return {
            "dark": dark,
            "bg": '#23272e' if dark else '#f0f0f0',
            "fg": '#f0f0f0' if dark else '#23272e',
            "entry_bg": '#2c313a' if dark else '#ffffff',
            "entry_fg": '#f0f0f0' if dark else '#23272e',
            "btn_bg": '#444b57' if dark else '#e0e0e0',
            "btn_fg": '#f0f0f0' if dark else '#23272e',
        }

    theme = theme_colors(is_dark_mode())
    root.configure(bg=theme["bg"])

    def style_widget(widget, is_entry=False, is_btn=False):
        widget.configure(
            bg=theme["entry_bg"] if is_entry else (theme["btn_bg"] if is_btn else theme["bg"]),
            fg=theme["entry_fg"] if is_entry else (theme["btn_fg"] if is_btn else theme["fg"]),
        )
        if is_btn:
            widget.configure(activebackground=theme["btn_bg"], activeforeground=theme["btn_fg"])
        # OptionMenu uses an internal Menu that needs separate styling.
        if isinstance(widget, tk.OptionMenu):
            try:
                widget.configure(activebackground=theme["btn_bg"], activeforeground=theme["btn_fg"], highlightthickness=0)
                widget["menu"].configure(
                    bg=theme["bg"],
                    fg=theme["fg"],
                    activebackground=theme["btn_bg"],
                    activeforeground=theme["btn_fg"],
                    relief="flat",
                    borderwidth=1,
                )
            except Exception:
                pass

    # Apply to root and frame
    frame = tk.Frame(root, bg=theme["bg"])
    frame.pack(padx=10, pady=10)

    users = list(load_all_users().keys())
    current_user = users[0] if users else DEFAULT_USER
    ensure_user_exists(current_user)
    user_var = tk.StringVar(value=current_user)
    pages = list(load_all_pages(current_user).keys())
    page_var = tk.StringVar(value=pages[0] if pages else DEFAULT_PAGE)

    def refresh_user_menu():
        menu = user_menu['menu']
        menu.delete(0, 'end')
        for name in load_all_users().keys():
            menu.add_command(label=name, command=lambda v=name: set_user(v))

    def update_page_menu():
        menu = page_menu['menu']
        menu.delete(0, 'end')
        for p in load_all_pages(user_var.get()).keys():
            menu.add_command(label=p, command=lambda v=p: set_page(v))

    def set_user(user):
        ensure_user_exists(user)
        user_var.set(user)
        available_pages = list(load_all_pages(user).keys())
        chosen_page = available_pages[0] if available_pages else DEFAULT_PAGE
        page_var.set(chosen_page)
        update_page_menu()
        refresh_listbox(listbox, user, chosen_page)

    def add_user_gui():
        new_user = themed_prompt(root, "Create Account", "Enter a new username:", dark=is_dark_mode(), initial_value="")
        if new_user is None:
            return
        new_user = new_user.strip()
        if not new_user:
            themed_message(root, "Input Error", "Username cannot be empty.", kind="warning", dark=is_dark_mode())
            return
        users_data = load_all_users()
        if new_user in users_data:
            themed_message(root, "Exists", "That username already exists.", kind="info", dark=is_dark_mode())
            set_user(new_user)
            return
        users_data[new_user] = {DEFAULT_PAGE: []}
        save_all_users(users_data)
        refresh_user_menu()
        set_user(new_user)

    def delete_user_gui():
        user = user_var.get()
        if not themed_confirm(root, "Delete User", f"Delete user '{user}' and all their pages, tasks, and history?", dark=is_dark_mode()):
            return

        users_data = load_all_users()
        if user not in users_data:
            themed_message(root, "Not found", "User does not exist.", kind="info", dark=is_dark_mode())
            refresh_user_menu()
            return

        del users_data[user]
        if not users_data:
            users_data[DEFAULT_USER] = {DEFAULT_PAGE: []}
        save_all_users(users_data)
        delete_user_history(user)
        refresh_user_menu()
        set_user(next(iter(users_data.keys())))

    def set_page(page):
        page_var.set(page)
        refresh_listbox(listbox, user_var.get(), page)

    def add_page_gui():
        new_page = themed_prompt(root, "New Page", "Enter new page name:", dark=is_dark_mode(), initial_value="")
        if new_page:
            pages = load_all_pages(user_var.get())
            if new_page in pages:
                themed_message(root, "Exists", "Page already exists.", kind="info", dark=is_dark_mode())
                return
            pages[new_page] = []
            save_all_pages(user_var.get(), pages)
            update_page_menu()
            set_page(new_page)

    user_menu = tk.OptionMenu(frame, user_var, *(users if users else [DEFAULT_USER]), command=lambda v: set_user(v))
    user_menu.grid(row=0, column=0, padx=5, pady=5)
    add_user_btn = tk.Button(frame, text="+ User", command=add_user_gui)
    add_user_btn.grid(row=0, column=1, padx=5, pady=5)
    del_user_btn = tk.Button(frame, text="- User", command=delete_user_gui)
    del_user_btn.grid(row=0, column=2, padx=5, pady=5)
    page_menu = tk.OptionMenu(frame, page_var, *(pages if pages else [DEFAULT_PAGE]), command=lambda v: set_page(v))
    page_menu.grid(row=0, column=3, padx=5, pady=5)
    add_page_btn = tk.Button(frame, text="+ Page", command=add_page_gui)
    add_page_btn.grid(row=0, column=4, padx=5, pady=5)
    style_widget(user_menu)
    style_widget(add_user_btn, is_btn=True)
    style_widget(del_user_btn, is_btn=True)
    style_widget(page_menu)
    style_widget(add_page_btn, is_btn=True)

    def delete_page_gui():
        page = page_var.get()
        pages = load_all_pages(user_var.get())
        if page not in pages:
            themed_message(root, "Not found", "Page does not exist.", kind="info", dark=is_dark_mode())
            return
        if themed_confirm(root, "Delete Page", f"Delete page '{page}' and all its tasks?", dark=is_dark_mode()):
            del pages[page]
            if not pages:
                pages[DEFAULT_PAGE] = []
            save_all_pages(user_var.get(), pages)
            update_page_menu()
            new_page = list(pages.keys())[0]
            set_page(new_page)

    del_page_btn = tk.Button(frame, text="- Page", command=delete_page_gui)
    del_page_btn.grid(row=0, column=5, padx=5, pady=5)
    style_widget(del_page_btn, is_btn=True)

    entry = tk.Entry(frame, width=30)
    entry.grid(row=0, column=6, padx=5, pady=5)
    style_widget(entry, is_entry=True)
    add_btn = tk.Button(frame, text="Add Task", command=lambda: add_task_gui(entry, listbox, user_var, page_var))
    add_btn.grid(row=0, column=7, padx=5, pady=5)
    style_widget(add_btn, is_btn=True)

    listbox = tk.Listbox(
        frame,
        width=60,
        height=10,
        bg=theme["entry_bg"],
        fg=theme["entry_fg"],
        selectbackground=theme["btn_bg"],
        selectforeground=theme["btn_fg"],
    )
    listbox.grid(row=1, column=0, columnspan=7, padx=5, pady=5)

    done_btn = tk.Button(frame, text="Mark as Done", command=lambda: mark_done_gui(listbox, user_var, page_var))
    done_btn.grid(row=2, column=0, pady=5)
    style_widget(done_btn, is_btn=True)

    delete_btn = tk.Button(frame, text="Delete Task", command=lambda: delete_task_gui(listbox, user_var, page_var))
    delete_btn.grid(row=2, column=1, pady=5)
    style_widget(delete_btn, is_btn=True)

    progress_btn = tk.Button(frame, text="Update Progress", command=lambda: update_progress_gui(listbox, user_var, page_var))
    progress_btn.grid(row=2, column=2, pady=5)
    style_widget(progress_btn, is_btn=True)

    def open_task_history():
        win = tk.Toplevel(root)
        win.title("Task History")
        win.resizable(False, False)
        win.transient(root)

        container = tk.Frame(win)
        container.pack(padx=12, pady=12, fill="both", expand=True)

        title_lbl = tk.Label(container, text=f"Recent Task History - {user_var.get()}", font=("Segoe UI", 12, "bold"))
        title_lbl.pack(anchor="w")

        history_list = tk.Listbox(container, width=90, height=12)
        history_list.pack(fill="both", expand=True, pady=(10, 0))

        def fill_history():
            history_list.delete(0, tk.END)
            history_items = get_task_history(user_var.get())
            if not history_items:
                history_list.insert(tk.END, "No recent task history yet.")
                return
            for item in history_items:
                action = item["action"].capitalize()
                sched = f" | Scheduled: {item['scheduled_time']}" if item.get("scheduled_time") else ""
                history_list.insert(
                    tk.END,
                    f"{action} | [{item['page']}] {item['description']} | Progress: {item['progress']}% | Time: {item['timestamp']}{sched}"
                )

        close_btn = tk.Button(container, text="Close", command=win.destroy)
        close_btn.pack(anchor="e", pady=(10, 0))

        def apply_history_theme():
            d = is_dark_mode()
            bg = '#23272e' if d else '#f0f0f0'
            fg = '#f0f0f0' if d else '#23272e'
            entry_bg = '#2c313a' if d else '#ffffff'
            btn_bg = '#444b57' if d else '#e0e0e0'
            win.configure(bg=bg)
            container.configure(bg=bg)
            title_lbl.configure(bg=bg, fg=fg)
            history_list.configure(bg=entry_bg, fg=fg, selectbackground=btn_bg, selectforeground=fg)
            close_btn.configure(bg=btn_bg, fg=fg, activebackground=btn_bg, activeforeground=fg)

        fill_history()
        apply_history_theme()
        win.bind("<Escape>", lambda _e: win.destroy())

    history_btn = tk.Button(frame, text="Task History", command=open_task_history)
    history_btn.grid(row=2, column=3, pady=5)
    style_widget(history_btn, is_btn=True)

    def open_focus_mode():
        win = tk.Toplevel(root)
        win.title("Focus Mode")
        win.resizable(False, False)
        win.transient(root)

        state = {
            "running": False,
            "remaining": 25 * 60,
            "job": None,
        }

        def fmt(secs):
            m = max(0, int(secs)) // 60
            s = max(0, int(secs)) % 60
            return f"{m:02d}:{s:02d}"

        container = tk.Frame(win)
        container.pack(padx=12, pady=12, fill="both", expand=True)

        title_lbl = tk.Label(container, text="Focus Timer", font=("Segoe UI", 12, "bold"))
        title_lbl.grid(row=0, column=0, columnspan=3, sticky="w")

        tk.Label(container, text="Minutes:").grid(row=1, column=0, sticky="w", pady=(10, 0))
        minutes_var = tk.StringVar(value="25")
        minutes_entry = tk.Entry(container, width=8, textvariable=minutes_var)
        minutes_entry.grid(row=1, column=1, sticky="w", padx=(8, 0), pady=(10, 0))

        time_lbl = tk.Label(container, text=fmt(state["remaining"]), font=("Segoe UI", 28, "bold"))
        time_lbl.grid(row=2, column=0, columnspan=3, pady=(12, 8))

        def apply_focus_theme():
            d = is_dark_mode()
            bg = '#23272e' if d else '#f0f0f0'
            fg = '#f0f0f0' if d else '#23272e'
            entry_bg = '#2c313a' if d else '#ffffff'
            btn_bg = '#444b57' if d else '#e0e0e0'
            btn_fg = fg

            win.configure(bg=bg)
            container.configure(bg=bg)
            for w in (title_lbl, time_lbl):
                w.configure(bg=bg, fg=fg)
            for w in container.grid_slaves():
                if isinstance(w, tk.Label) and w not in (title_lbl, time_lbl):
                    w.configure(bg=bg, fg=fg)
            minutes_entry.configure(bg=entry_bg, fg=fg, insertbackground=fg)
            for b in (start_btn, pause_btn, stop_btn, set_btn):
                b.configure(bg=btn_bg, fg=btn_fg, activebackground=btn_bg, activeforeground=btn_fg)

        def tick():
            if not state["running"]:
                return
            state["remaining"] -= 1
            time_lbl.configure(text=fmt(state["remaining"]))
            apply_focus_theme()
            if state["remaining"] <= 0:
                state["running"] = False
                show_notification("Focus complete", "Your focus timer finished.")
                themed_message(win, "Focus complete", "Your focus timer finished.", kind="info", dark=is_dark_mode())
                return
            state["job"] = win.after(1000, tick)

        def set_minutes():
            try:
                mins = int(minutes_var.get().strip())
                if mins <= 0:
                    raise ValueError
            except Exception:
                themed_message(win, "Input Error", "Minutes must be a positive number.", kind="warning", dark=is_dark_mode())
                return
            state["remaining"] = mins * 60
            time_lbl.configure(text=fmt(state["remaining"]))

        def start():
            if state["running"]:
                return
            if state["remaining"] <= 0:
                set_minutes()
            state["running"] = True
            time_lbl.configure(text=fmt(state["remaining"]))
            state["job"] = win.after(1000, tick)

        def pause():
            state["running"] = False
            if state["job"] is not None:
                try:
                    win.after_cancel(state["job"])
                except Exception:
                    pass
                state["job"] = None

        def stop():
            pause()
            state["remaining"] = 25 * 60
            minutes_var.set("25")
            time_lbl.configure(text=fmt(state["remaining"]))

        btn_row = tk.Frame(container)
        btn_row.grid(row=3, column=0, columnspan=3, pady=(8, 0), sticky="e")

        set_btn = tk.Button(btn_row, text="Set", command=set_minutes)
        start_btn = tk.Button(btn_row, text="Start", command=start)
        pause_btn = tk.Button(btn_row, text="Pause", command=pause)
        stop_btn = tk.Button(btn_row, text="Stop", command=stop)

        stop_btn.pack(side="right")
        pause_btn.pack(side="right", padx=(0, 8))
        start_btn.pack(side="right", padx=(0, 8))
        set_btn.pack(side="right", padx=(0, 8))

        def on_close():
            pause()
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)
        win.bind("<Escape>", lambda _e: on_close())
        apply_focus_theme()

    def open_tools():
        win = tk.Toplevel(root)
        win.title("Tools")
        win.resizable(False, False)
        win.transient(root)

        container = tk.Frame(win)
        container.pack(padx=12, pady=12, fill="both", expand=True)

        title_lbl = tk.Label(container, text="Useful Tools", font=("Segoe UI", 12, "bold"))
        title_lbl.pack(anchor="w")

        tools_wrap = tk.Frame(container)
        tools_wrap.pack(fill="both", expand=True, pady=(10, 0))

        tools_canvas = tk.Canvas(tools_wrap, width=760, height=420, highlightthickness=0)
        tools_scroll = tk.Scrollbar(tools_wrap, orient="vertical", command=tools_canvas.yview)
        buttons_frame = tk.Frame(tools_canvas)

        buttons_frame.bind(
            "<Configure>",
            lambda _e: tools_canvas.configure(scrollregion=tools_canvas.bbox("all"))
        )
        tools_canvas.create_window((0, 0), window=buttons_frame, anchor="nw")
        tools_canvas.configure(yscrollcommand=tools_scroll.set)

        tools_canvas.pack(side="left", fill="both", expand=True)
        tools_scroll.pack(side="right", fill="y")

        def theme_pack():
            d = is_dark_mode()
            return {
                "dark": d,
                "bg": '#23272e' if d else '#f0f0f0',
                "fg": '#f0f0f0' if d else '#23272e',
                "entry_bg": '#2c313a' if d else '#ffffff',
                "btn_bg": '#444b57' if d else '#e0e0e0',
            }

        def apply_tools_theme():
            t = theme_pack()
            win.configure(bg=t["bg"])
            container.configure(bg=t["bg"])
            tools_wrap.configure(bg=t["bg"])
            buttons_frame.configure(bg=t["bg"])
            tools_canvas.configure(bg=t["bg"])
            title_lbl.configure(bg=t["bg"], fg=t["fg"])
            for b in tool_buttons:
                b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

        def make_themed_window(title, *, width=0, height=0):
            w = tk.Toplevel(win)
            w.title(title)
            w.resizable(False, False)
            w.transient(win)
            cont = tk.Frame(w)
            cont.pack(padx=12, pady=12, fill="both", expand=True)
            return w, cont

        def _set_text(widget, value):
            widget.delete("1.0", tk.END)
            widget.insert("1.0", value)

        def _copy_text(owner, value):
            try:
                owner.clipboard_clear()
                owner.clipboard_append(value)
            except Exception:
                themed_message(owner, "Copy", "Could not copy to clipboard.", kind="warning", dark=is_dark_mode())

        def _slugify_text(text):
            text = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower())
            return text.strip("-")

        def _unique_preserve_order(items):
            seen = set()
            result = []
            for item in items:
                if item not in seen:
                    seen.add(item)
                    result.append(item)
            return result

        def _parse_numbers(text):
            values = []
            for token in re.split(r"[\s,]+", text.strip()):
                if token:
                    values.append(float(token))
            if not values:
                raise ValueError("Enter at least one number.")
            return values

        def _parse_dt(value):
            value = value.strip()
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
                try:
                    return datetime.strptime(value, fmt)
                except Exception:
                    pass
            raise ValueError("Use YYYY-MM-DD or YYYY-MM-DD HH:MM[:SS].")

        def _binary_decode(text):
            cleaned = re.sub(r"[^01]", "", text)
            if not cleaned or len(cleaned) % 8 != 0:
                raise ValueError("Binary input must contain full bytes.")
            return bytes(int(cleaned[i:i + 8], 2) for i in range(0, len(cleaned), 8)).decode("utf-8", errors="replace")

        def open_text_transform_tool(title, transform, *, input_label="Input:", output_label="Output:", action_label="Run", default_input=""):
            w, cont = make_themed_window(title)
            input_lbl = tk.Label(cont, text=input_label)
            input_lbl.pack(anchor="w")
            inp = tk.Text(cont, width=48, height=8, wrap="word")
            inp.pack(fill="both", expand=True, pady=(6, 0))
            output_lbl = tk.Label(cont, text=output_label)
            output_lbl.pack(anchor="w", pady=(8, 0))
            out = tk.Text(cont, width=48, height=8, wrap="word")
            out.pack(fill="both", expand=True, pady=(6, 0))
            if default_input:
                inp.insert("1.0", default_input)

            def run():
                raw = inp.get("1.0", tk.END).rstrip("\n")
                try:
                    result = transform(raw)
                except Exception as exc:
                    themed_message(w, title, str(exc) or "Could not process input.", kind="warning", dark=is_dark_mode())
                    return
                _set_text(out, str(result))

            btn_row = tk.Frame(cont)
            btn_row.pack(fill="x", pady=(10, 0))
            run_btn = tk.Button(btn_row, text=action_label, command=run)
            copy_btn = tk.Button(btn_row, text="Copy", command=lambda: _copy_text(w, out.get("1.0", tk.END).rstrip("\n")))
            clear_btn = tk.Button(btn_row, text="Clear", command=lambda: (_set_text(inp, ""), _set_text(out, "")))
            clear_btn.pack(side="right")
            copy_btn.pack(side="right", padx=(0, 8))
            run_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                btn_row.configure(bg=t["bg"])
                for lab in (input_lbl, output_lbl):
                    lab.configure(bg=t["bg"], fg=t["fg"])
                for txt in (inp, out):
                    txt.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (run_btn, copy_btn, clear_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()

        def open_form_output_tool(title, fields, compute, *, action_label="Calculate", output_label="Output:"):
            w, cont = make_themed_window(title)
            vars_by_name = {}
            labels = []
            entries = []

            for row, (name, label, default) in enumerate(fields):
                lab = tk.Label(cont, text=label)
                lab.grid(row=row, column=0, sticky="w", pady=(0 if row == 0 else 8, 0))
                val = tk.StringVar(value=default)
                ent = tk.Entry(cont, textvariable=val, width=28)
                ent.grid(row=row, column=1, sticky="w", padx=(8, 0), pady=(0 if row == 0 else 8, 0))
                vars_by_name[name] = val
                labels.append(lab)
                entries.append(ent)

            output_lbl = tk.Label(cont, text=output_label)
            output_lbl.grid(row=len(fields), column=0, columnspan=2, sticky="w", pady=(10, 0))
            out = tk.Text(cont, width=48, height=6, wrap="word")
            out.grid(row=len(fields) + 1, column=0, columnspan=2, sticky="we", pady=(6, 0))

            def run():
                values = {name: var.get() for name, var in vars_by_name.items()}
                try:
                    result = compute(values)
                except Exception as exc:
                    themed_message(w, title, str(exc) or "Could not calculate result.", kind="warning", dark=is_dark_mode())
                    return
                _set_text(out, str(result))

            btn_row = tk.Frame(cont)
            btn_row.grid(row=len(fields) + 2, column=0, columnspan=2, sticky="e", pady=(10, 0))
            run_btn = tk.Button(btn_row, text=action_label, command=run)
            copy_btn = tk.Button(btn_row, text="Copy", command=lambda: _copy_text(w, out.get("1.0", tk.END).rstrip("\n")))
            clear_btn = tk.Button(btn_row, text="Clear", command=lambda: _set_text(out, ""))
            clear_btn.pack(side="right")
            copy_btn.pack(side="right", padx=(0, 8))
            run_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                btn_row.configure(bg=t["bg"])
                for lab in labels + [output_lbl]:
                    lab.configure(bg=t["bg"], fg=t["fg"])
                for ent in entries:
                    ent.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                out.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (run_btn, copy_btn, clear_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            run()

        def open_stopwatch():
            w, cont = make_themed_window("Stopwatch")
            state = {"running": False, "start": 0.0, "elapsed": 0.0, "job": None}
            lbl = tk.Label(cont, text="00:00.0", font=("Segoe UI", 28, "bold"))
            lbl.pack()

            def fmt(sec):
                sec = max(0.0, float(sec))
                m = int(sec // 60)
                s = sec - (m * 60)
                return f"{m:02d}:{s:04.1f}"

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                lbl.configure(bg=t["bg"], fg=t["fg"])
                for b in (start_btn, pause_btn, reset_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])
                if state["running"]:
                    w.after(1500, apply)

            def tick():
                if not state["running"]:
                    return
                total = state["elapsed"] + (time.perf_counter() - state["start"])
                lbl.configure(text=fmt(total))
                state["job"] = w.after(100, tick)

            def start():
                if state["running"]:
                    return
                state["running"] = True
                state["start"] = time.perf_counter()
                tick()
                apply()

            def pause():
                if not state["running"]:
                    return
                state["running"] = False
                state["elapsed"] += time.perf_counter() - state["start"]
                if state["job"] is not None:
                    try:
                        w.after_cancel(state["job"])
                    except Exception:
                        pass
                    state["job"] = None

            def reset():
                pause()
                state["elapsed"] = 0.0
                lbl.configure(text=fmt(0.0))
                apply()

            row = tk.Frame(cont)
            row.pack(pady=(10, 0))
            start_btn = tk.Button(row, text="Start", command=start)
            pause_btn = tk.Button(row, text="Pause", command=pause)
            reset_btn = tk.Button(row, text="Reset", command=reset)
            reset_btn.pack(side="right")
            pause_btn.pack(side="right", padx=(0, 8))
            start_btn.pack(side="right", padx=(0, 8))

            def on_close():
                pause()
                w.destroy()

            w.protocol("WM_DELETE_WINDOW", on_close)
            w.bind("<Escape>", lambda _e: on_close())
            apply()

        def open_countdown():
            w, cont = make_themed_window("Countdown Timer")
            state = {"running": False, "remaining": 5 * 60, "job": None}
            top = tk.Frame(cont)
            top.pack(fill="x")
            tk.Label(top, text="Minutes:").pack(side="left")
            mins_var = tk.StringVar(value="5")
            mins_entry = tk.Entry(top, width=8, textvariable=mins_var)
            mins_entry.pack(side="left", padx=(8, 0))
            lbl = tk.Label(cont, text="05:00", font=("Segoe UI", 28, "bold"))
            lbl.pack(pady=(10, 0))

            def fmt(secs):
                m = max(0, int(secs)) // 60
                s = max(0, int(secs)) % 60
                return f"{m:02d}:{s:02d}"

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                top.configure(bg=t["bg"])
                for lab in top.pack_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                mins_entry.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                lbl.configure(bg=t["bg"], fg=t["fg"])
                for b in (set_btn, start_btn, pause_btn, reset_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])
                if state["running"]:
                    w.after(1500, apply)

            def set_minutes():
                try:
                    mins = int(mins_var.get().strip())
                    if mins <= 0:
                        raise ValueError
                except Exception:
                    themed_message(w, "Input Error", "Minutes must be a positive number.", kind="warning", dark=is_dark_mode())
                    return
                state["remaining"] = mins * 60
                lbl.configure(text=fmt(state["remaining"]))

            def tick():
                if not state["running"]:
                    return
                state["remaining"] -= 1
                lbl.configure(text=fmt(state["remaining"]))
                if state["remaining"] <= 0:
                    state["running"] = False
                    show_notification("Timer finished", "Countdown finished.")
                    themed_message(w, "Timer finished", "Countdown finished.", kind="info", dark=is_dark_mode())
                    return
                state["job"] = w.after(1000, tick)

            def start():
                if state["running"]:
                    return
                if state["remaining"] <= 0:
                    set_minutes()
                state["running"] = True
                tick()
                apply()

            def pause():
                state["running"] = False
                if state["job"] is not None:
                    try:
                        w.after_cancel(state["job"])
                    except Exception:
                        pass
                    state["job"] = None

            def reset():
                pause()
                mins_var.set("5")
                state["remaining"] = 5 * 60
                lbl.configure(text=fmt(state["remaining"]))
                apply()

            row = tk.Frame(cont)
            row.pack(pady=(10, 0))
            set_btn = tk.Button(row, text="Set", command=set_minutes)
            start_btn = tk.Button(row, text="Start", command=start)
            pause_btn = tk.Button(row, text="Pause", command=pause)
            reset_btn = tk.Button(row, text="Reset", command=reset)
            reset_btn.pack(side="right")
            pause_btn.pack(side="right", padx=(0, 8))
            start_btn.pack(side="right", padx=(0, 8))
            set_btn.pack(side="right", padx=(0, 8))

            def on_close():
                pause()
                w.destroy()

            w.protocol("WM_DELETE_WINDOW", on_close)
            w.bind("<Escape>", lambda _e: on_close())
            apply()

        _ops = {
            ast.Add: op.add,
            ast.Sub: op.sub,
            ast.Mult: op.mul,
            ast.Div: op.truediv,
            ast.FloorDiv: op.floordiv,
            ast.Mod: op.mod,
            ast.Pow: op.pow,
            ast.USub: op.neg,
            ast.UAdd: op.pos,
        }

        def _safe_eval(expr: str):
            node = ast.parse(expr, mode="eval").body
            def _eval(n):
                if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
                    return n.value
                if isinstance(n, ast.BinOp) and type(n.op) in _ops:
                    return _ops[type(n.op)](_eval(n.left), _eval(n.right))
                if isinstance(n, ast.UnaryOp) and type(n.op) in _ops:
                    return _ops[type(n.op)](_eval(n.operand))
                raise ValueError("Invalid expression")
            return _eval(node)

        def open_calculator():
            w, cont = make_themed_window("Calculator")
            expr_var = tk.StringVar(value="")
            entry = tk.Entry(cont, textvariable=expr_var, width=28)
            entry.pack(fill="x")
            out_lbl = tk.Label(cont, text="", font=("Segoe UI", 12, "bold"))
            out_lbl.pack(anchor="w", pady=(8, 0))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                entry.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                out_lbl.configure(bg=t["bg"], fg=t["fg"])
                for b in (eval_btn, clear_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            def do_eval():
                expr = expr_var.get().strip()
                if not expr:
                    out_lbl.configure(text="")
                    return
                try:
                    res = _safe_eval(expr)
                except Exception:
                    themed_message(w, "Calculator", "Invalid expression.", kind="warning", dark=is_dark_mode())
                    return
                out_lbl.configure(text=str(res))

            row = tk.Frame(cont)
            row.pack(fill="x", pady=(10, 0))
            eval_btn = tk.Button(row, text="=", command=do_eval)
            clear_btn = tk.Button(row, text="Clear", command=lambda: (expr_var.set(""), out_lbl.configure(text="")))
            clear_btn.pack(side="right")
            eval_btn.pack(side="right", padx=(0, 8))
            entry.bind("<Return>", lambda _e: do_eval())
            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            entry.focus_set()

        def open_notes():
            w, cont = make_themed_window("Quick Notes")
            notes_path = os.path.join(os.getcwd(), "notes.txt")
            text = tk.Text(cont, width=56, height=14, wrap="word")
            text.pack(fill="both", expand=True)

            def load_notes():
                try:
                    if os.path.exists(notes_path):
                        with open(notes_path, "r", encoding="utf-8") as f:
                            text.delete("1.0", tk.END)
                            text.insert("1.0", f.read())
                except Exception:
                    themed_message(w, "Notes", "Could not load notes.txt", kind="warning", dark=is_dark_mode())

            def save_notes():
                try:
                    with open(notes_path, "w", encoding="utf-8") as f:
                        f.write(text.get("1.0", tk.END).rstrip() + "\n")
                    themed_message(w, "Notes", "Saved to notes.txt", kind="info", dark=is_dark_mode())
                except Exception:
                    themed_message(w, "Notes", "Could not save notes.txt", kind="error", dark=is_dark_mode())

            btn_row = tk.Frame(cont)
            btn_row.pack(fill="x", pady=(10, 0))
            save_btn = tk.Button(btn_row, text="Save", command=save_notes)
            reload_btn = tk.Button(btn_row, text="Reload", command=load_notes)
            reload_btn.pack(side="right")
            save_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                btn_row.configure(bg=t["bg"])
                text.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (save_btn, reload_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            load_notes()

        def open_world_clock():
            w, cont = make_themed_window("World Clock")
            tk.Label(cont, text="Timezone:").grid(row=0, column=0, sticky="w")
            tzs = ["UTC", "Europe/London", "Europe/Paris", "Asia/Riyadh", "Asia/Dubai", "Asia/Tokyo", "America/New_York"]
            tz_var = tk.StringVar(value="UTC")
            tz_menu = tk.OptionMenu(cont, tz_var, *tzs)
            tz_menu.grid(row=0, column=1, sticky="w", padx=(8, 0))
            lbl = tk.Label(cont, text="", font=("Segoe UI", 20, "bold"))
            lbl.grid(row=1, column=0, columnspan=2, pady=(12, 0))
            job = {"id": None}

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                for lab in cont.grid_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                tz_menu.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"], highlightthickness=0)
                try:
                    tz_menu["menu"].configure(bg=t["bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"], relief="flat", borderwidth=1)
                except Exception:
                    pass
                lbl.configure(bg=t["bg"], fg=t["fg"])

            def tick():
                try:
                    z = ZoneInfo(tz_var.get())
                    now = datetime.now(tz=z).strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    now = "Invalid timezone"
                lbl.configure(text=now)
                apply()
                job["id"] = w.after(1000, tick)

            def on_close():
                if job["id"] is not None:
                    try:
                        w.after_cancel(job["id"])
                    except Exception:
                        pass
                w.destroy()

            w.protocol("WM_DELETE_WINDOW", on_close)
            w.bind("<Escape>", lambda _e: on_close())
            tick()

        def open_counter():
            w, cont = make_themed_window("Counter")
            path = os.path.join(os.getcwd(), "counter.json")
            try:
                if os.path.exists(path):
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        value = int(data.get("value", 0))
                else:
                    value = 0
            except Exception:
                value = 0
            val = {"n": value}
            lbl = tk.Label(cont, text=str(val["n"]), font=("Segoe UI", 28, "bold"))
            lbl.pack()

            def save():
                try:
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump({"value": val["n"]}, f, indent=2)
                except Exception:
                    themed_message(w, "Counter", "Could not save counter.json", kind="warning", dark=is_dark_mode())

            def inc():
                val["n"] += 1
                lbl.configure(text=str(val["n"]))
                save()

            def dec():
                val["n"] -= 1
                lbl.configure(text=str(val["n"]))
                save()

            def reset():
                val["n"] = 0
                lbl.configure(text="0")
                save()

            row = tk.Frame(cont)
            row.pack(pady=(10, 0))
            plus_btn = tk.Button(row, text="+1", command=inc, width=6)
            minus_btn = tk.Button(row, text="-1", command=dec, width=6)
            reset_btn = tk.Button(row, text="Reset", command=reset, width=8)
            reset_btn.pack(side="right")
            minus_btn.pack(side="right", padx=(0, 8))
            plus_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                row.configure(bg=t["bg"])
                lbl.configure(bg=t["bg"], fg=t["fg"])
                for b in (plus_btn, minus_btn, reset_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()

        # --- 10 more tools ---
        def open_password_generator():
            w, cont = make_themed_window("Password Generator")
            tk.Label(cont, text="Length:").grid(row=0, column=0, sticky="w")
            length_var = tk.StringVar(value="16")
            length_entry = tk.Entry(cont, width=8, textvariable=length_var)
            length_entry.grid(row=0, column=1, sticky="w", padx=(8, 0))
            sym_var = tk.BooleanVar(value=True)
            sym_chk = tk.Checkbutton(cont, text="Include symbols", variable=sym_var)
            sym_chk.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 0))
            out_var = tk.StringVar(value="")
            out_entry = tk.Entry(cont, textvariable=out_var, width=32)
            out_entry.grid(row=2, column=0, columnspan=2, sticky="we", pady=(10, 0))

            def gen():
                try:
                    n = int(length_var.get().strip())
                    if n < 6 or n > 64:
                        raise ValueError
                except Exception:
                    themed_message(w, "Input Error", "Length must be 6..64.", kind="warning", dark=is_dark_mode())
                    return
                alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
                symbols = "!@#$%^&*()-_=+[]{};:,.?/"
                chars = alphabet + (symbols if sym_var.get() else "")
                out_var.set("".join(random.choice(chars) for _ in range(n)))

            def copy():
                try:
                    w.clipboard_clear()
                    w.clipboard_append(out_var.get())
                except Exception:
                    themed_message(w, "Copy", "Could not copy to clipboard.", kind="warning", dark=is_dark_mode())

            btn_row = tk.Frame(cont)
            btn_row.grid(row=3, column=0, columnspan=2, sticky="e", pady=(10, 0))
            gen_btn = tk.Button(btn_row, text="Generate", command=gen)
            copy_btn = tk.Button(btn_row, text="Copy", command=copy)
            copy_btn.pack(side="right")
            gen_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                for lab in cont.grid_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                sym_chk.configure(bg=t["bg"], fg=t["fg"], activebackground=t["bg"], activeforeground=t["fg"], selectcolor=t["bg"])
                for e in (length_entry, out_entry):
                    e.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                btn_row.configure(bg=t["bg"])
                for b in (gen_btn, copy_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            gen()

        def open_random_picker():
            w, cont = make_themed_window("Random Picker")
            tk.Label(cont, text="Items (one per line):").pack(anchor="w")
            text = tk.Text(cont, width=44, height=10, wrap="word")
            text.pack(fill="both", expand=True, pady=(6, 0))
            out_lbl = tk.Label(cont, text="", font=("Segoe UI", 12, "bold"))
            out_lbl.pack(anchor="w", pady=(8, 0))

            def pick():
                items = [x.strip() for x in text.get("1.0", tk.END).splitlines() if x.strip()]
                if not items:
                    themed_message(w, "Random Picker", "Add some items first.", kind="warning", dark=is_dark_mode())
                    return
                out_lbl.configure(text=random.choice(items))

            btn_row = tk.Frame(cont)
            btn_row.pack(fill="x", pady=(10, 0))
            pick_btn = tk.Button(btn_row, text="Pick one", command=pick)
            pick_btn.pack(side="right")

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                btn_row.configure(bg=t["bg"])
                for lab in cont.pack_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                text.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                pick_btn.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()

        def open_text_tools():
            w, cont = make_themed_window("Text Tools")
            tk.Label(cont, text="Text:").pack(anchor="w")
            text = tk.Text(cont, width=44, height=8, wrap="word")
            text.pack(fill="both", expand=True, pady=(6, 0))

            def transform(kind):
                s = text.get("1.0", tk.END).rstrip("\n")
                if kind == "upper":
                    out = s.upper()
                elif kind == "lower":
                    out = s.lower()
                elif kind == "title":
                    out = s.title()
                elif kind == "trim":
                    out = "\n".join(line.strip() for line in s.splitlines()).strip()
                else:
                    out = s
                text.delete("1.0", tk.END)
                text.insert("1.0", out)

            row = tk.Frame(cont)
            row.pack(fill="x", pady=(10, 0))
            upper_btn = tk.Button(row, text="UPPER", command=lambda: transform("upper"))
            lower_btn = tk.Button(row, text="lower", command=lambda: transform("lower"))
            title_btn = tk.Button(row, text="Title", command=lambda: transform("title"))
            trim_btn = tk.Button(row, text="Trim", command=lambda: transform("trim"))
            trim_btn.pack(side="right")
            title_btn.pack(side="right", padx=(0, 6))
            lower_btn.pack(side="right", padx=(0, 6))
            upper_btn.pack(side="right", padx=(0, 6))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                row.configure(bg=t["bg"])
                for lab in cont.pack_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                text.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (upper_btn, lower_btn, title_btn, trim_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()

        def open_base64_tool():
            w, cont = make_themed_window("Base64 Encode/Decode")
            tk.Label(cont, text="Input:").pack(anchor="w")
            inp = tk.Text(cont, width=44, height=7, wrap="word")
            inp.pack(fill="both", expand=True, pady=(6, 0))
            tk.Label(cont, text="Output:").pack(anchor="w", pady=(8, 0))
            out = tk.Text(cont, width=44, height=7, wrap="word")
            out.pack(fill="both", expand=True, pady=(6, 0))

            def encode():
                b = inp.get("1.0", tk.END).rstrip("\n").encode("utf-8", errors="replace")
                out.delete("1.0", tk.END)
                out.insert("1.0", base64.b64encode(b).decode("ascii"))

            def decode():
                s = inp.get("1.0", tk.END).strip()
                try:
                    b = base64.b64decode(s, validate=True)
                    out_s = b.decode("utf-8", errors="replace")
                except Exception:
                    themed_message(w, "Base64", "Invalid base64 input.", kind="warning", dark=is_dark_mode())
                    return
                out.delete("1.0", tk.END)
                out.insert("1.0", out_s)

            row = tk.Frame(cont)
            row.pack(fill="x", pady=(10, 0))
            enc_btn = tk.Button(row, text="Encode", command=encode)
            dec_btn = tk.Button(row, text="Decode", command=decode)
            dec_btn.pack(side="right")
            enc_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                row.configure(bg=t["bg"])
                for lab in cont.pack_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                for txt in (inp, out):
                    txt.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (enc_btn, dec_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()

        def open_url_tool():
            w, cont = make_themed_window("URL Encode/Decode")
            tk.Label(cont, text="Raw text:").pack(anchor="w")
            raw_var = tk.StringVar(value="")
            raw_entry = tk.Entry(cont, textvariable=raw_var, width=46)
            raw_entry.pack(fill="x", pady=(6, 0))

            tk.Label(cont, text="Encoded URL:").pack(anchor="w", pady=(10, 0))
            enc_var = tk.StringVar(value="")
            enc_entry = tk.Entry(cont, textvariable=enc_var, width=46)
            enc_entry.pack(fill="x", pady=(6, 0))

            def enc():
                enc_var.set(urllib.parse.quote(raw_var.get(), safe=""))

            def dec():
                raw_var.set(urllib.parse.unquote(enc_var.get()))

            row = tk.Frame(cont)
            row.pack(fill="x", pady=(10, 0))
            enc_btn = tk.Button(row, text="Encode", command=enc)
            dec_btn = tk.Button(row, text="Decode", command=dec)
            dec_btn.pack(side="right")
            enc_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                row.configure(bg=t["bg"])
                for lab in cont.pack_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                for e in (raw_entry, enc_entry):
                    e.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (enc_btn, dec_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            raw_entry.focus_set()

        def open_unit_converter():
            w, cont = make_themed_window("Unit Converter")
            mode_var = tk.StringVar(value="C → F")
            modes = ["C → F", "F → C", "km → miles", "miles → km", "kg → lb", "lb → kg"]
            mode_menu = tk.OptionMenu(cont, mode_var, *modes)
            mode_menu.pack(anchor="w")
            val_var = tk.StringVar(value="0")
            val_entry = tk.Entry(cont, textvariable=val_var, width=18)
            val_entry.pack(anchor="w", pady=(8, 0))
            out_lbl = tk.Label(cont, text="", font=("Segoe UI", 12, "bold"))
            out_lbl.pack(anchor="w", pady=(10, 0))

            def convert():
                try:
                    x = float(val_var.get().strip())
                except Exception:
                    themed_message(w, "Converter", "Enter a number.", kind="warning", dark=is_dark_mode())
                    return
                m = mode_var.get()
                if m == "C → F":
                    y = x * 9 / 5 + 32
                elif m == "F → C":
                    y = (x - 32) * 5 / 9
                elif m == "km → miles":
                    y = x * 0.621371
                elif m == "miles → km":
                    y = x / 0.621371
                elif m == "kg → lb":
                    y = x * 2.20462
                else:
                    y = x / 2.20462
                out_lbl.configure(text=str(round(y, 6)))

            btn_row = tk.Frame(cont)
            btn_row.pack(fill="x", pady=(10, 0))
            conv_btn = tk.Button(btn_row, text="Convert", command=convert)
            conv_btn.pack(side="right")

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                btn_row.configure(bg=t["bg"])
                mode_menu.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"], highlightthickness=0)
                try:
                    mode_menu["menu"].configure(bg=t["bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"], relief="flat", borderwidth=1)
                except Exception:
                    pass
                val_entry.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                out_lbl.configure(bg=t["bg"], fg=t["fg"])
                conv_btn.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            convert()

        def open_clipboard():
            w, cont = make_themed_window("Clipboard")
            tk.Label(cont, text="Text:").pack(anchor="w")
            txt = tk.Text(cont, width=44, height=8, wrap="word")
            txt.pack(fill="both", expand=True, pady=(6, 0))

            def paste():
                try:
                    s = w.clipboard_get()
                except Exception:
                    s = ""
                txt.delete("1.0", tk.END)
                txt.insert("1.0", s)

            def copy():
                try:
                    w.clipboard_clear()
                    w.clipboard_append(txt.get("1.0", tk.END).rstrip("\n"))
                except Exception:
                    themed_message(w, "Clipboard", "Could not copy.", kind="warning", dark=is_dark_mode())

            row = tk.Frame(cont)
            row.pack(fill="x", pady=(10, 0))
            paste_btn = tk.Button(row, text="Paste", command=paste)
            copy_btn = tk.Button(row, text="Copy", command=copy)
            copy_btn.pack(side="right")
            paste_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                row.configure(bg=t["bg"])
                for lab in cont.pack_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                txt.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (paste_btn, copy_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            paste()

        def open_uuid_tool():
            w, cont = make_themed_window("UUID Generator")
            out_var = tk.StringVar(value=str(uuid.uuid4()))
            out = tk.Entry(cont, textvariable=out_var, width=40)
            out.pack(fill="x")

            def gen():
                out_var.set(str(uuid.uuid4()))

            def copy():
                try:
                    w.clipboard_clear()
                    w.clipboard_append(out_var.get())
                except Exception:
                    themed_message(w, "UUID", "Could not copy.", kind="warning", dark=is_dark_mode())

            row = tk.Frame(cont)
            row.pack(fill="x", pady=(10, 0))
            gen_btn = tk.Button(row, text="New UUID", command=gen)
            copy_btn = tk.Button(row, text="Copy", command=copy)
            copy_btn.pack(side="right")
            gen_btn.pack(side="right", padx=(0, 8))

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                row.configure(bg=t["bg"])
                out.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                for b in (gen_btn, copy_btn):
                    b.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()

        def open_date_diff():
            w, cont = make_themed_window("Date Difference")
            tk.Label(cont, text="Date A (YYYY-MM-DD):").grid(row=0, column=0, sticky="w")
            a_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
            a_entry = tk.Entry(cont, textvariable=a_var, width=16)
            a_entry.grid(row=0, column=1, sticky="w", padx=(8, 0))
            tk.Label(cont, text="Date B (YYYY-MM-DD):").grid(row=1, column=0, sticky="w", pady=(8, 0))
            b_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
            b_entry = tk.Entry(cont, textvariable=b_var, width=16)
            b_entry.grid(row=1, column=1, sticky="w", padx=(8, 0), pady=(8, 0))
            out_lbl = tk.Label(cont, text="", font=("Segoe UI", 12, "bold"))
            out_lbl.grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

            def calc():
                try:
                    da = datetime.strptime(a_var.get().strip(), "%Y-%m-%d").date()
                    db = datetime.strptime(b_var.get().strip(), "%Y-%m-%d").date()
                except Exception:
                    themed_message(w, "Dates", "Use YYYY-MM-DD.", kind="warning", dark=is_dark_mode())
                    return
                out_lbl.configure(text=f"{abs((db - da).days)} days")

            btn_row = tk.Frame(cont)
            btn_row.grid(row=3, column=0, columnspan=2, sticky="e", pady=(10, 0))
            calc_btn = tk.Button(btn_row, text="Calculate", command=calc)
            calc_btn.pack(side="right")

            def apply():
                t = theme_pack()
                w.configure(bg=t["bg"])
                cont.configure(bg=t["bg"])
                btn_row.configure(bg=t["bg"])
                for lab in cont.grid_slaves():
                    if isinstance(lab, tk.Label):
                        lab.configure(bg=t["bg"], fg=t["fg"])
                for e in (a_entry, b_entry):
                    e.configure(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])
                out_lbl.configure(bg=t["bg"], fg=t["fg"])
                calc_btn.configure(bg=t["btn_bg"], fg=t["fg"], activebackground=t["btn_bg"], activeforeground=t["fg"])

            w.bind("<Escape>", lambda _e: w.destroy())
            apply()
            calc()

        tool_defs = [
            ("Stopwatch", open_stopwatch),
            ("Countdown", open_countdown),
            ("Calculator", open_calculator),
            ("Quick Notes", open_notes),
            ("World Clock", open_world_clock),
            ("Counter", open_counter),
            ("Password", open_password_generator),
            ("Random Picker", open_random_picker),
            ("Text Tools", open_text_tools),
            ("Base64", open_base64_tool),
            ("URL Encode", open_url_tool),
            ("Converter", open_unit_converter),
            ("Clipboard", open_clipboard),
            ("UUID", open_uuid_tool),
            ("Date Diff", open_date_diff),
        ]
        extra_tool_defs = [
            ("Reverse Text", lambda: open_text_transform_tool("Reverse Text", lambda s: s[::-1])),
            ("Sort Lines", lambda: open_text_transform_tool("Sort Lines", lambda s: "\n".join(sorted(s.splitlines(), key=str.lower)))),
            ("Unique Lines", lambda: open_text_transform_tool("Unique Lines", lambda s: "\n".join(_unique_preserve_order(s.splitlines())))),
            ("Remove Empty", lambda: open_text_transform_tool("Remove Empty Lines", lambda s: "\n".join(line for line in s.splitlines() if line.strip()))),
            ("Slugify", lambda: open_text_transform_tool("Slugify", _slugify_text)),
            ("ROT13", lambda: open_text_transform_tool("ROT13", lambda s: s.translate(str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", "NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm")))),
            ("HTML Escape", lambda: open_text_transform_tool("HTML Escape", html.escape)),
            ("HTML Unescape", lambda: open_text_transform_tool("HTML Unescape", html.unescape)),
            ("JSON Pretty", lambda: open_text_transform_tool("JSON Pretty Print", lambda s: json.dumps(json.loads(s), indent=2, ensure_ascii=False))),
            ("JSON Minify", lambda: open_text_transform_tool("JSON Minify", lambda s: json.dumps(json.loads(s), separators=(",", ":"), ensure_ascii=False))),
            ("JSON Valid", lambda: open_text_transform_tool("JSON Validate", lambda s: (json.loads(s), "Valid JSON")[1])),
            ("Wrap Text", lambda: open_text_transform_tool("Wrap Text", lambda s: "\n".join(textwrap.fill(line, width=72) if line.strip() else "" for line in s.splitlines() or [s]))),
            ("Unwrap Text", lambda: open_text_transform_tool("Unwrap Text", lambda s: " ".join(s.split()))),
            ("Extract Num", lambda: open_text_transform_tool("Extract Numbers", lambda s: "\n".join(re.findall(r"-?\d+(?:\.\d+)?", s)))),
            ("Strip Spaces", lambda: open_text_transform_tool("Strip Extra Spaces", lambda s: " ".join(s.split()))),
            ("Swap Case", lambda: open_text_transform_tool("Swap Case", lambda s: s.swapcase())),
            ("Title Case", lambda: open_text_transform_tool("Title Case", lambda s: s.title())),
            ("Casefold", lambda: open_text_transform_tool("Casefold", lambda s: s.casefold())),
            ("Line Numbers", lambda: open_text_transform_tool("Add Line Numbers", lambda s: "\n".join(f"{i}. {line}" for i, line in enumerate(s.splitlines(), 1)))),
            ("Shuffle Lines", lambda: open_text_transform_tool("Shuffle Lines", lambda s: "\n".join(random.sample(s.splitlines(), len(s.splitlines()))) if s.splitlines() else "")),
            ("Sort Words", lambda: open_text_transform_tool("Sort Words", lambda s: " ".join(sorted(s.split(), key=str.lower)))),
            ("Reverse Words", lambda: open_text_transform_tool("Reverse Words", lambda s: " ".join(reversed(s.split())))),
            ("Unique Words", lambda: open_text_transform_tool("Unique Words", lambda s: " ".join(_unique_preserve_order(s.split())))),
            ("Hex Encode", lambda: open_text_transform_tool("Hex Encode", lambda s: s.encode("utf-8").hex())),
            ("Hex Decode", lambda: open_text_transform_tool("Hex Decode", lambda s: bytes.fromhex(re.sub(r"\s+", "", s)).decode("utf-8", errors="replace"))),
            ("Bin Encode", lambda: open_text_transform_tool("Binary Encode", lambda s: " ".join(format(b, "08b") for b in s.encode("utf-8")))),
            ("Bin Decode", lambda: open_text_transform_tool("Binary Decode", _binary_decode)),
            ("CSV To Lines", lambda: open_text_transform_tool("CSV To Lines", lambda s: "\n".join(item.strip() for item in s.split(",") if item.strip()))),
            ("Lines To CSV", lambda: open_text_transform_tool("Lines To CSV", lambda s: ", ".join(line.strip() for line in s.splitlines() if line.strip()))),
            ("Lowercase", lambda: open_text_transform_tool("Lowercase", lambda s: s.lower())),
            ("Uppercase", lambda: open_text_transform_tool("Uppercase", lambda s: s.upper())),
            ("Trim Lines", lambda: open_text_transform_tool("Trim Each Line", lambda s: "\n".join(line.strip() for line in s.splitlines()))),
            ("First Line", lambda: open_text_transform_tool("First Line", lambda s: s.splitlines()[0] if s.splitlines() else "")),
            ("Last Line", lambda: open_text_transform_tool("Last Line", lambda s: s.splitlines()[-1] if s.splitlines() else "")),
            ("URL Parts", lambda: open_text_transform_tool("URL Parts", lambda s: json.dumps({"scheme": urllib.parse.urlparse(s).scheme, "netloc": urllib.parse.urlparse(s).netloc, "path": urllib.parse.urlparse(s).path, "query": urllib.parse.parse_qs(urllib.parse.urlparse(s).query), "fragment": urllib.parse.urlparse(s).fragment}, indent=2))),
            ("URL B64 Enc", lambda: open_text_transform_tool("Base64 URL-safe Encode", lambda s: base64.urlsafe_b64encode(s.encode("utf-8")).decode("ascii"))),
            ("URL B64 Dec", lambda: open_text_transform_tool("Base64 URL-safe Decode", lambda s: base64.urlsafe_b64decode(s.encode("ascii")).decode("utf-8", errors="replace"))),
            ("Char Count", lambda: open_form_output_tool("Character Count", [("text", "Text", "Paste text here")], lambda v: str(len(v["text"])))),
            ("Word Count", lambda: open_form_output_tool("Word Count", [("text", "Text", "Paste text here")], lambda v: str(len(v["text"].split())))),
            ("Line Count", lambda: open_form_output_tool("Line Count", [("text", "Text", "Line 1\nLine 2")], lambda v: str(len(v["text"].splitlines())))),
            ("Sent Count", lambda: open_form_output_tool("Sentence Count", [("text", "Text", "This is one. This is two!")], lambda v: str(len([x for x in re.split(r"[.!?]+", v["text"]) if x.strip()])))),
            ("Read Time", lambda: open_form_output_tool("Reading Time", [("text", "Text", "Paste text here")], lambda v: f"{max(1, math.ceil(len(v['text'].split()) / 200))} minute(s)")),
            ("SHA256", lambda: open_form_output_tool("SHA256", [("text", "Text", "")], lambda v: hashlib.sha256(v["text"].encode("utf-8")).hexdigest(), action_label="Hash")),
            ("SHA1", lambda: open_form_output_tool("SHA1", [("text", "Text", "")], lambda v: hashlib.sha1(v["text"].encode("utf-8")).hexdigest(), action_label="Hash")),
            ("MD5", lambda: open_form_output_tool("MD5", [("text", "Text", "")], lambda v: hashlib.md5(v["text"].encode("utf-8")).hexdigest(), action_label="Hash")),
            ("SHA512", lambda: open_form_output_tool("SHA512", [("text", "Text", "")], lambda v: hashlib.sha512(v["text"].encode("utf-8")).hexdigest(), action_label="Hash")),
            ("BLAKE2b", lambda: open_form_output_tool("BLAKE2b", [("text", "Text", "")], lambda v: hashlib.blake2b(v["text"].encode("utf-8")).hexdigest(), action_label="Hash")),
            ("Coin Flip", lambda: open_form_output_tool("Coin Flip", [], lambda _v: random.choice(["Heads", "Tails"]), action_label="Flip")),
            ("Dice Roll", lambda: open_form_output_tool("Dice Roller", [("sides", "Sides", "6"), ("count", "Roll count", "1")], lambda v: ", ".join(str(random.randint(1, int(v["sides"]))) for _ in range(max(1, int(v["count"])))) if int(v["sides"]) > 1 else (_ for _ in ()).throw(ValueError("Sides must be greater than 1.")), action_label="Roll")),
            ("Rand Number", lambda: open_form_output_tool("Random Number", [("low", "Min", "1"), ("high", "Max", "100")], lambda v: str(random.randint(int(v["low"]), int(v["high"]))), action_label="Generate")),
            ("PIN Gen", lambda: open_form_output_tool("PIN Generator", [("digits", "Digits", "6")], lambda v: "".join(random.choice("0123456789") for _ in range(max(1, int(v["digits"])))), action_label="Generate")),
            ("Passphrase", lambda: open_form_output_tool("Passphrase", [("words", "Words", "4")], lambda v: "-".join(random.choice(["amber", "river", "falcon", "mint", "stone", "pixel", "cactus", "orbit", "harbor", "sunset", "cedar", "violet"]) for _ in range(max(2, int(v["words"])))), action_label="Generate")),
            ("Hex Color", lambda: open_form_output_tool("Random Hex Color", [], lambda _v: "#" + "".join(random.choice("0123456789ABCDEF") for _ in range(6)), action_label="Generate")),
            ("UUID Batch", lambda: open_form_output_tool("UUID Batch", [("count", "How many", "5")], lambda v: "\n".join(str(uuid.uuid4()) for _ in range(max(1, min(50, int(v["count"]))))), action_label="Generate")),
            ("Lorem", lambda: open_form_output_tool("Lorem Lines", [("count", "Lines", "3")], lambda v: "\n".join("Lorem ipsum dolor sit amet, consectetur adipiscing elit." for _ in range(max(1, min(20, int(v["count"]))))), action_label="Generate")),
            ("Now Stamp", lambda: open_form_output_tool("Current Timestamp", [], lambda _v: f"Local: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\nEpoch: {int(time.time())}", action_label="Refresh")),
            ("Epoch Date", lambda: open_form_output_tool("Epoch To Date", [("epoch", "Epoch seconds", str(int(time.time())))], lambda v: _parse_dt(datetime.fromtimestamp(float(v["epoch"])).strftime("%Y-%m-%d %H:%M:%S")).strftime("%Y-%m-%d %H:%M:%S"), action_label="Convert")),
            ("Date Epoch", lambda: open_form_output_tool("Date To Epoch", [("date", "Date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))], lambda v: str(int(_parse_dt(v["date"]).timestamp())), action_label="Convert")),
            ("Add Days", lambda: open_form_output_tool("Add Days To Date", [("date", "Date", datetime.now().strftime("%Y-%m-%d")), ("days", "Days", "7")], lambda v: (_parse_dt(v["date"]) + timedelta(days=int(v["days"]))).strftime("%Y-%m-%d %H:%M:%S"), action_label="Calculate")),
            ("Weekday", lambda: open_form_output_tool("Weekday Finder", [("date", "Date", datetime.now().strftime("%Y-%m-%d"))], lambda v: _parse_dt(v["date"]).strftime("%A"), action_label="Find")),
            ("Calendar", lambda: open_form_output_tool("Month Calendar", [("year", "Year", str(datetime.now().year)), ("month", "Month", str(datetime.now().month))], lambda v: calendar.month(int(v["year"]), int(v["month"])), action_label="Show")),
            ("Age Days", lambda: open_form_output_tool("Age In Days", [("birth", "Birth date", "2000-01-01")], lambda v: str((_parse_dt(datetime.now().strftime('%Y-%m-%d')) - _parse_dt(v["birth"])).days), action_label="Calculate")),
            ("Days Until", lambda: open_form_output_tool("Days Until Date", [("date", "Target date", datetime.now().strftime("%Y-%m-%d"))], lambda v: str((_parse_dt(v["date"]).date() - datetime.now().date()).days), action_label="Calculate")),
            ("Date Compare", lambda: open_form_output_tool("Compare Dates", [("a", "Date A", datetime.now().strftime("%Y-%m-%d")), ("b", "Date B", datetime.now().strftime("%Y-%m-%d"))], lambda v: f"{abs((_parse_dt(v['b']) - _parse_dt(v['a'])).days)} day(s)", action_label="Compare")),
            ("Leap Year", lambda: open_form_output_tool("Leap Year Check", [("year", "Year", str(datetime.now().year))], lambda v: "Leap year" if calendar.isleap(int(v["year"])) else "Not a leap year", action_label="Check")),
            ("Quarter", lambda: open_form_output_tool("Quarter Finder", [("date", "Date", datetime.now().strftime("%Y-%m-%d"))], lambda v: f"Q{((_parse_dt(v['date']).month - 1) // 3) + 1}", action_label="Find")),
            ("Days Month", lambda: open_form_output_tool("Days In Month", [("year", "Year", str(datetime.now().year)), ("month", "Month", str(datetime.now().month))], lambda v: str(calendar.monthrange(int(v["year"]), int(v["month"]))[1]), action_label="Calculate")),
            ("Percent Of", lambda: open_form_output_tool("Percentage Of", [("part", "Part", "25"), ("whole", "Whole", "200")], lambda v: str((float(v["part"]) / float(v["whole"])) * 100), action_label="Calculate")),
            ("Pct Change", lambda: open_form_output_tool("Percent Change", [("old", "Old value", "100"), ("new", "New value", "125")], lambda v: str(((float(v["new"]) - float(v["old"])) / float(v["old"])) * 100), action_label="Calculate")),
            ("Tip Calc", lambda: open_form_output_tool("Tip Calculator", [("bill", "Bill total", "100"), ("tip", "Tip %", "15")], lambda v: f"Tip: {round(float(v['bill']) * float(v['tip']) / 100, 2)}\nTotal: {round(float(v['bill']) * (1 + float(v['tip']) / 100), 2)}", action_label="Calculate")),
            ("Split Bill", lambda: open_form_output_tool("Split Bill", [("bill", "Bill total", "100"), ("people", "People", "4"), ("tip", "Tip %", "0")], lambda v: str(round((float(v["bill"]) * (1 + float(v["tip"]) / 100)) / max(1, int(v["people"])), 2)), action_label="Calculate")),
            ("BMI", lambda: open_form_output_tool("BMI Calculator", [("kg", "Weight kg", "70"), ("cm", "Height cm", "175")], lambda v: str(round(float(v["kg"]) / ((float(v["cm"]) / 100) ** 2), 2)), action_label="Calculate")),
            ("Rect Area", lambda: open_form_output_tool("Rectangle Area", [("width", "Width", "5"), ("height", "Height", "8")], lambda v: str(float(v["width"]) * float(v["height"])), action_label="Calculate")),
            ("Circle Area", lambda: open_form_output_tool("Circle Area", [("radius", "Radius", "5")], lambda v: str(round(math.pi * (float(v["radius"]) ** 2), 6)), action_label="Calculate")),
            ("Discount", lambda: open_form_output_tool("Discount Price", [("price", "Original price", "100"), ("discount", "Discount %", "20")], lambda v: str(round(float(v["price"]) * (1 - float(v["discount"]) / 100), 2)), action_label="Calculate")),
            ("Interest", lambda: open_form_output_tool("Compound Interest", [("principal", "Principal", "1000"), ("rate", "Rate %", "5"), ("years", "Years", "2")], lambda v: str(round(float(v["principal"]) * ((1 + float(v["rate"]) / 100) ** float(v["years"])), 2)), action_label="Calculate")),
            ("Sum Nums", lambda: open_form_output_tool("Sum Numbers", [("nums", "Numbers", "1 2 3 4")], lambda v: str(sum(_parse_numbers(v["nums"]))), action_label="Calculate")),
            ("Avg Nums", lambda: open_form_output_tool("Average Numbers", [("nums", "Numbers", "1 2 3 4")], lambda v: str(sum(_parse_numbers(v["nums"])) / len(_parse_numbers(v["nums"]))), action_label="Calculate")),
            ("Min Num", lambda: open_form_output_tool("Minimum Number", [("nums", "Numbers", "5 2 8 1")], lambda v: str(min(_parse_numbers(v["nums"]))), action_label="Calculate")),
            ("Max Num", lambda: open_form_output_tool("Maximum Number", [("nums", "Numbers", "5 2 8 1")], lambda v: str(max(_parse_numbers(v["nums"]))), action_label="Calculate")),
            ("Range Num", lambda: open_form_output_tool("Number Range", [("nums", "Numbers", "5 2 8 1")], lambda v: str(max(_parse_numbers(v["nums"])) - min(_parse_numbers(v["nums"]))), action_label="Calculate")),
            ("Sort Nums", lambda: open_form_output_tool("Sort Numbers", [("nums", "Numbers", "5 2 8 1")], lambda v: ", ".join(str(n) for n in sorted(_parse_numbers(v["nums"]))), action_label="Sort")),
            ("Unique Num", lambda: open_form_output_tool("Unique Numbers", [("nums", "Numbers", "1 2 2 3 3 4")], lambda v: ", ".join(str(n) for n in _unique_preserve_order(_parse_numbers(v["nums"]))), action_label="Filter")),
            ("Prime Check", lambda: open_form_output_tool("Prime Check", [("n", "Integer", "29")], lambda v: "Prime" if int(v["n"]) > 1 and all(int(v["n"]) % i for i in range(2, int(int(v["n"]) ** 0.5) + 1)) else "Not prime", action_label="Check")),
            ("Factorial", lambda: open_form_output_tool("Factorial", [("n", "Integer", "5")], lambda v: str(math.factorial(int(v["n"]))), action_label="Calculate")),
            ("Dec To Bin", lambda: open_form_output_tool("Decimal To Binary", [("n", "Decimal", "42")], lambda v: format(int(v["n"]), "b"), action_label="Convert")),
            ("Bin To Dec", lambda: open_form_output_tool("Binary To Decimal", [("n", "Binary", "101010")], lambda v: str(int(v["n"].strip(), 2)), action_label="Convert")),
            ("Dec To Hex", lambda: open_form_output_tool("Decimal To Hex", [("n", "Decimal", "255")], lambda v: format(int(v["n"]), "X"), action_label="Convert")),
            ("Hex To Dec", lambda: open_form_output_tool("Hex To Decimal", [("n", "Hex", "FF")], lambda v: str(int(v["n"].strip(), 16)), action_label="Convert")),
            ("C To F", lambda: open_form_output_tool("Celsius To Fahrenheit", [("n", "Celsius", "25")], lambda v: str((float(v["n"]) * 9 / 5) + 32), action_label="Convert")),
            ("F To C", lambda: open_form_output_tool("Fahrenheit To Celsius", [("n", "Fahrenheit", "77")], lambda v: str((float(v["n"]) - 32) * 5 / 9), action_label="Convert")),
            ("Km To Mi", lambda: open_form_output_tool("Kilometers To Miles", [("n", "Kilometers", "10")], lambda v: str(float(v["n"]) * 0.621371), action_label="Convert")),
            ("Mi To Km", lambda: open_form_output_tool("Miles To Kilometers", [("n", "Miles", "6.2")], lambda v: str(float(v["n"]) / 0.621371), action_label="Convert")),
            ("Kg To Lb", lambda: open_form_output_tool("Kilograms To Pounds", [("n", "Kilograms", "10")], lambda v: str(float(v["n"]) * 2.20462), action_label="Convert")),
            ("Lb To Kg", lambda: open_form_output_tool("Pounds To Kilograms", [("n", "Pounds", "22")], lambda v: str(float(v["n"]) / 2.20462), action_label="Convert")),
            ("Clamp Num", lambda: open_form_output_tool("Clamp Number", [("n", "Value", "15"), ("low", "Min", "0"), ("high", "Max", "10")], lambda v: str(min(max(float(v["n"]), float(v["low"])), float(v["high"]))), action_label="Clamp")),
            ("Format Num", lambda: open_form_output_tool("Number Formatter", [("n", "Number", "1234567.8912"), ("digits", "Decimals", "2")], lambda v: f"{float(v['n']):,.{int(v['digits'])}f}", action_label="Format")),
            ("Repeat Text", lambda: open_form_output_tool("Repeat Text", [("text", "Text", "hello"), ("count", "Count", "3")], lambda v: v["text"] * max(1, int(v["count"])), action_label="Repeat")),
        ]
        tool_defs.extend(extra_tool_defs[:max(0, 100 - len(tool_defs))])

        tool_buttons = []
        cols = 5
        for i, (label, fn) in enumerate(tool_defs):
            r = 1 + (i // cols)
            c = i % cols
            b = tk.Button(buttons_frame, text=label, width=16, command=fn)
            b.grid(row=r, column=c, padx=6, pady=(10 if r == 1 else 6, 6))
            tool_buttons.append(b)

        win.bind("<Escape>", lambda _e: win.destroy())
        apply_tools_theme()

    focus_btn = tk.Button(frame, text="Focus Mode", command=open_focus_mode)
    focus_btn.grid(row=2, column=4, pady=5)
    style_widget(focus_btn, is_btn=True)

    tools_btn = tk.Button(frame, text="Tools", command=open_tools)
    tools_btn.grid(row=2, column=5, pady=5)
    style_widget(tools_btn, is_btn=True)

    def open_readme():
        path = os.path.join(os.getcwd(), "README.TXT")
        try:
            if not os.path.exists(path):
                with open(path, "w", encoding="utf-8") as f:
                    f.write("Task Scheduler\n\n- Add tasks\n- Schedule tasks\n- Use Focus Mode and Tools\n")
            if platform.system() == "Windows":
                os.startfile(path)  # type: ignore[attr-defined]
            else:
                themed_message(root, "Read Me", f"README.TXT is at:\n{path}", kind="info", dark=is_dark_mode())
        except Exception:
            themed_message(root, "Read Me", "Could not open README.TXT", kind="error", dark=is_dark_mode())

    readme_btn = tk.Button(frame, text="Read Me", command=open_readme)
    readme_btn.grid(row=3, column=0, pady=(0, 5))
    style_widget(readme_btn, is_btn=True)

    def apply_theme():
        root.configure(bg=theme["bg"])
        frame.configure(bg=theme["bg"])

        style_widget(user_menu)
        style_widget(add_user_btn, is_btn=True)
        style_widget(page_menu)
        style_widget(add_page_btn, is_btn=True)
        style_widget(del_page_btn, is_btn=True)
        style_widget(entry, is_entry=True)
        style_widget(add_btn, is_btn=True)
        style_widget(done_btn, is_btn=True)
        style_widget(delete_btn, is_btn=True)
        style_widget(progress_btn, is_btn=True)
        style_widget(history_btn, is_btn=True)
        style_widget(focus_btn, is_btn=True)
        style_widget(tools_btn, is_btn=True)
        style_widget(readme_btn, is_btn=True)

        listbox.configure(
            bg=theme["entry_bg"],
            fg=theme["entry_fg"],
            selectbackground=theme["btn_bg"],
            selectforeground=theme["btn_fg"],
        )

    def watch_system_theme():
        nonlocal theme
        new_theme = theme_colors(is_dark_mode())
        if new_theme["dark"] != theme["dark"]:
            theme = new_theme
            apply_theme()
        root.after(1500, watch_system_theme)

    apply_theme()
    watch_system_theme()

    def show_notification(title, msg):
        if HAS_PLYER:
            notification.notify(title=title, message=msg, timeout=10)
        else:
            themed_message(root, title, msg, kind="info", dark=is_dark_mode())

    def notify_due_tasks():
        already_notified = set()
        while True:
            users = load_all_users()
            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            for user_name, pages in users.items():
                for page, tasks in pages.items():
                    for idx, task in enumerate(tasks):
                        sched = task.get('scheduled_time')
                        key = f"{user_name}:{page}:{idx}:{sched}"
                        if sched and not task.get('done') and sched == now and key not in already_notified:
                            show_notification("Task Due!", f"{user_name}: {task['description']} (Page: {page})")
                            already_notified.add(key)
            time.sleep(60)

    def create_image():
        try:
            img = Image.open(r'C:/Users/Daoud/AppData/Local/Temp/ai-chat-attachment-11288493905311354613.png')
            img = img.convert('RGBA')
            img = img.resize((32, 32), Image.LANCZOS)
            return img
        except Exception:
            image = Image.new('RGB', (32, 32), color=(73, 109, 137))
            d = ImageDraw.Draw(image)
            d.rectangle([8, 8, 24, 24], fill=(255, 255, 255))
            d.text((11, 11), 'T', fill=(0, 0, 0))
            return image

    def on_quit(icon, item):
        icon.stop()
        root.destroy()

    def show_window(icon, item):
        root.after(0, root.deiconify)

    def hide_window():
        root.withdraw()

    menu = (pystray.MenuItem('Show', show_window), pystray.MenuItem('Quit', on_quit))
    icon = pystray.Icon("TaskScheduler", create_image(), "Task Scheduler", menu)

    def run_tray():
        icon.run()

    root.protocol('WM_DELETE_WINDOW', hide_window)
    threading.Thread(target=notify_due_tasks, daemon=True).start()
    threading.Thread(target=run_tray, daemon=True).start()
    refresh_user_menu()
    update_page_menu()
    refresh_listbox(listbox, user_var.get(), page_var.get())
    update_page_menu()
    root.mainloop()

if __name__ == '__main__':
    main()
