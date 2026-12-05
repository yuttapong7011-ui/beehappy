"""
BeeHappy 2.1 · Hive Console — สุ่ม Reset อัตโนมัติ แล้วหยุดเมื่อได้ค่าที่ต้องการ

ใหม่ใน 2.4.0:
  • โหมดที่ 7 "🎩 Luna Hat": หมวด Luna Jade ที่หลัง Reset ต้อง "เลือกฝั่งซ้าย/ขวา แล้วกด Select"
    อ่านค่าทั้ง 2 ฝั่ง (Pre-changes / Post-changes) เทียบกับเป้าหมาย → ตรงฝั่งไหนก็คลิกฝั่งนั้น + Select แล้วหยุด
    ถ้ายังไม่ตรง เลือกฝั่ง (เก็บซ้าย / เก็บฝั่งที่ดีกว่า / เก็บขวา / ไม่เลือก) + Select แล้ว Reset ต่อให้เอง

ใหม่ใน 2.3.0:
  • ไม่สร้างไฟล์ตั้งค่าข้าง .exe อีกต่อไป: เก็บทุกอย่างใน Registry (HKCU\\Software\\BeeHappy)
    นำเข้าค่าจากไฟล์เก่าให้อัตโนมัติ · ไฟล์ log / ภาพ debug ย้ายไป %LOCALAPPDATA%\\BeeHappy

ใหม่ใน 2.2.0:
  • โหมดที่ 6 "🖱 Auto Click": อัดขั้นตอนคลิกหลายจุด (เช่น กด + แล้วกดยืนยัน) แล้วคลิกซ้ำให้เอง
    ทำงานหลังวินโดว์ได้ (เมาส์ไม่ขยับ) / ตั้งเวลารอต่อขั้นเอง / ตั้งปุ่มลัดได้ รวมถึงปุ่มข้างเมาส์

ใหม่ใน 2.1.3:
  • หมวด Rune: แก้ชื่อสกิล Ice Spear เป็น Ice Sphere

ใหม่ใน 2.1.1:
  • popup แจ้งปัญหา: ถ้าโปรแกรมทำงานไม่ได้/หยุดเอง จะบอกว่าพลาดที่ขั้นตอนไหน เกิดจากอะไร ต้องแก้อย่างไร (มีปุ่มพาไปแท็บที่ต้องแก้)
    ครอบคลุม: ลืมตั้งปุ่ม/กรอบ/หน้าต่างเกม, ไม่พบ Tesseract, เป้าหมายที่เป็นไปไม่ได้, ค่าที่กรอกผิด, ตำแหน่งตกขอบจอ,
    ภาพดำ/ว่าง, คลิกแล้วภาพไม่เปลี่ยน, อ่านค่าไม่ครบ, สุ่มครบจำนวนสูงสุดแล้วไม่เจอ, หยุดฉุกเฉิน, ข้อผิดพลาดอื่นๆ
  • แก้บั๊ก: สุ่มครบจำนวนสูงสุดแล้วไม่เจอ เดิมโชว์แถบสีเขียว ✅ เหมือนสำเร็จ

ใหม่ใน 2.1.0:
  • เมื่อสุ่มได้ค่าที่ต้องการ จะมี popup เด้งขึ้นมา อธิบายผลตามโหมด (Jade Luna / Rune / Ancient / Weapon / Clothing)
  • หมวด Rune เพิ่มสกิล Spade Ace

หน้าตาใหม่ทั้งหมด: มีหน้า Launcher สวยๆ ตรวจความพร้อมก่อนเข้าโปรแกรม แล้วเข้าหน้าต่างหลัก 3 ส่วน
  • แถบหกเหลี่ยมซ้าย  : สลับโหมด Jade Luna / Rune / Ancient / Weapon / Clothing ได้ทันที
  • เวิร์กสเปซกลาง    : ① เชื่อมกับเกม  ② ตั้งเป้าหมาย  ③ ความเร็ว & ระบบ  (พร้อมชิปบอกความพร้อม + สรุปเงื่อนไขสด)
  • แผงควบคุมขวา      : วงแหวนนับรอบ  สถิติสด  กราฟคะแนน  ปุ่มเริ่ม/หยุด (F5 / F6)  และบันทึกการทำงาน

เอนจินอ่านค่า (OCR) / ตรวจเงื่อนไข / คลิก และค่าตั้งค่า (เก็บใน Registry) ใช้ชุดเดิม จึงนำค่าเก่ามาใช้ต่อได้ทันที

ต้องมี (ถ้ารันผ่าน Python):  pip install pyautogui mss pytesseract opencv-python pillow numpy pywin32
และติดตั้ง Tesseract OCR  (ถ้าสร้างเป็น .exe ด้วย build_beehappy_exe.bat จะรวม Tesseract ไว้ในไฟล์ให้แล้ว)
วางไฟล์ BeeHappy_Gif.gif ไว้โฟลเดอร์เดียวกับโปรแกรมเพื่อให้ตัวผึ้งขยับ
"""
import collections
import colorsys
import difflib
import hashlib
import io
import itertools
import json
import math
import os
import queue
import random
import re
import sys
import threading
import traceback
import subprocess
import time
import urllib.request
import wave
try:
    import winreg
except ImportError:      # ไม่ใช่ Windows (เช่น ทดสอบบนเครื่องอื่น) -> ใช้ไฟล์แทน
    winreg = None
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, ttk

try:  # ให้พิกัดเมาส์กับภาพหน้าจอตรงกันเมื่อจอตั้งขยาย (Scale) ไม่ใช่ 100%
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

import cv2
import mss
import numpy as np
import pyautogui
import pytesseract
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageSequence, ImageTk


try:
    import win32api
    import win32gui
    import win32ui
    HAS_WIN32 = True
except Exception:
    HAS_WIN32 = False

try:    # Discord Rich Presence (ไม่มีไลบรารี/ไม่มี Discord ก็ใช้โปรแกรมต่อได้ปกติ)
    import asyncio
    from pypresence import Presence
except Exception:
    Presence = None

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

try:  # ทำให้ time.sleep แม่น ~1ms ทุกเครื่อง (ค่าเริ่มต้นของ Windows ~15.6ms ต่างกันตามเครื่อง/แผนพลังงาน)
    import atexit
    ctypes.windll.winmm.timeBeginPeriod(1)
    atexit.register(lambda: ctypes.windll.winmm.timeEndPeriod(1))
except Exception:
    pass

try:  # ให้ Windows มองเป็นโปรแกรมของตัวเอง (ไอคอน/การจัดกลุ่มบน taskbar ถูกต้อง ไม่ไปรวมกับ python.exe)
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("BeeHappy.HiveConsole")
except Exception:
    pass


def show_in_taskbar(win):
    """ทำให้หน้าต่างแบบไร้ขอบ (overrideredirect) มีปุ่มบน taskbar ด้วย
    ต้องเรียกหลังหน้าต่างถูกสร้างแล้ว (เช่น ผ่าน after)"""
    if os.name != "nt":
        return
    try:
        win.update_idletasks()
        u = ctypes.windll.user32
        u.GetParent.restype = ctypes.c_void_p
        u.GetParent.argtypes = [ctypes.c_void_p]
        u.GetWindowLongPtrW.restype = ctypes.c_ssize_t
        u.GetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int]
        u.SetWindowLongPtrW.restype = ctypes.c_ssize_t
        u.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
        hwnd = u.GetParent(win.winfo_id()) or win.winfo_id()
        GWL_EXSTYLE, WS_EX_APPWINDOW, WS_EX_TOOLWINDOW = -20, 0x00040000, 0x00000080
        st = u.GetWindowLongPtrW(hwnd, GWL_EXSTYLE)
        st = (st & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
        win.withdraw()                      # ต้องซ่อนแล้วโชว์ใหม่ Windows ถึงจะอัปเดตปุ่ม taskbar
        u.SetWindowLongPtrW(hwnd, GWL_EXSTYLE, st)
        win.after(10, win.deiconify)
    except Exception:
        pass


APP_NAME = "BeeHappy"
GIF_NAME = "BeeHappy_Gif.gif"
ICO_NAME = "BeeHappy.ico"

# ---- อัปเดตอัตโนมัติ: ทุกครั้งที่ปล่อยเวอร์ชันใหม่ ให้เพิ่มเลขนี้ แล้วอัปโหลด version.json + BeeHappy.exe
APP_VERSION = "2.4.0"
UPDATE_URL = "https://github.com/yuttapong7011-ui/beehappy/releases/latest/download/version.json"   # ลิงก์ตรงไปที่ไฟล์ version.json (https) เช่น https://raw.githubusercontent.com/ชื่อ/รีโป/main/version.json  (ว่าง = ปิดระบบอัปเดต)

# ---- Discord สถานะ "กำลังเล่น BeeHappy": ใส่ Application ID จาก https://discord.com/developers/applications  (ว่าง = ปิดฟีเจอร์นี้)
DISCORD_APP_ID = "1576460708458139820"
DISCORD_SHOW_MODE = True    # True = โชว์โหมด/เป้าหมาย/จำนวน Reset   False = โชว์แค่ "กำลังใช้งานโปรแกรม"
DISCORD_ART_KEY = "beehappy"   # ชื่อ key ของรูปใน Rich Presence > Art Assets (ไม่มีรูปก็ไม่เป็นไร)

EXTRA_PREFIX = "4"   # OCR บางทีอ่านเครื่องหมาย + เป็นเลข 4 เกินมา (+150% -> 4150)
WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON = 0x0200, 0x0201, 0x0202, 0x0001

APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))

# ---------------------------------------------------------------- ที่เก็บค่าตั้งค่า
# ค่าทั้งหมด (ตั้งค่า / ธีม / โหมดล่าสุด / Auto Click / ข้ามหน้า Launcher) เก็บใน Windows Registry
#   HKEY_CURRENT_USER\Software\BeeHappy   -> ข้างไฟล์ .exe จึงไม่มีไฟล์อื่นเลย
# ไฟล์ log / ภาพ debug (สร้างเฉพาะตอนเกิดปัญหา) เก็บที่ %LOCALAPPDATA%\BeeHappy
REG_PATH = r"Software\BeeHappy"
DATA_DIR = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "BeeHappy")


def data_path(name):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
    except Exception:
        pass
    return os.path.join(DATA_DIR, name)


def store_get(name, legacy_file=None):
    """อ่านค่าข้อความจาก Registry; ถ้ายังไม่มีและมีไฟล์เก่าข้างโปรแกรม -> นำเข้ามาใส่ Registry ให้ 1 ครั้ง"""
    if winreg:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH) as k:
                return winreg.QueryValueEx(k, name)[0]
        except OSError:
            pass
    if legacy_file:
        try:
            with open(os.path.join(APP_DIR, legacy_file), encoding="utf-8") as f:
                txt = f.read()
            store_set(name, txt)
            return txt
        except Exception:
            pass
    return None


def store_set(name, text):
    if winreg:
        try:
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
                winreg.SetValueEx(k, name, 0, winreg.REG_SZ, text)
            return True
        except OSError:
            return False
    try:        # สำรองสำหรับระบบที่ไม่มี Registry
        with open(os.path.join(APP_DIR, name + ".cfg"), "w", encoding="utf-8") as f:
            f.write(text)
        return True
    except Exception:
        return False


def store_del(name):
    if winreg:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, name)
        except OSError:
            pass
    else:
        try:
            os.remove(os.path.join(APP_DIR, name + ".cfg"))
        except OSError:
            pass


def store_has(name, legacy_file=None):
    return store_get(name, legacy_file) is not None


LEGACY_FILES = {"jade": "settings_6slot.json", "rune": "settings_rune.json"}   # นำค่าเก่ามาใช้ต่อให้อัตโนมัติ

SKILLS = [
    "Finish Attack", "Moon Blade Dance", "Maelstrom Howl", "Dark Crash", "Over Line",
    "Wind Breaker", "Range Ender", "Revolution Ballista", "Hurricane Dance", "Rising Storm",
    "Tornado Shot", "Rolling Lava", "Ice Sphere", "Laser Cutter", "Switch Gravity",
    "Deadly Smoke", "Justice Crash", "Judgment Hammer", "Shock Smash", "Mind Breaker",
    "Sawblade", "Splash", "Big Mecha Bomb", "Ice Beam", "Force Out",
    "Dynamic Vortex", "Rampage Claw", "Specter of Pain", "Gust Dementia", "Praetor",
    "Flash Tempest", "Artful Chaser", "Punishment", "Sunshine Spark", "Nightfall",
    "Shadow Overive", "Rough Sweep", "Poking Beehive", "Fatal Stinger", "Counter Flare",
    "Grudge", "Flow up", "Limit Runner", "Cast Cassia", "Sword Storm", "Phase Blade",
]
# สกิลที่มีเฉพาะหมวด Rune (ไม่ปนเข้าไปในรายการของ Jade Luna) เติมที่นี่ได้เลยถ้ามีเพิ่ม
RUNE_ONLY_SKILLS = ["Spade Ace"]
STAT_NAMES = [
    "2nd Specialization", "Main Skill ATK", "Secondary Skill ATK", "Ultimate Skill ATK",
    "Class Mastery", "Class Mastery 3",
    "Dreamy Dragon Jade", "Blood Moon Dragon Jade", "Verdure Dragon Jade",
    "Magic Def", "Defense", "Magic ATK", "Land Crush ATK", "Sacrifice ATK",
    "Avoid Shot ATK", "Fire ATK",
]


def unique_options(*lists):
    """รวมรายการตัวเลือก ถ้าชื่อซ้ำ (ไม่สนตัวพิมพ์/ช่องว่าง) เก็บไว้แค่อันเดียว"""
    seen, out = set(), []
    for lst in lists:
        for x in lst:
            k = re.sub(r"\s+", "", x).lower()
            if k not in seen:
                seen.add(k)
                out.append(x)
    return out

PROFILES = {
    "jade": {
        "name": "Jade Luna", "tab": "🌙 Jade Luna · 6 ช่อง", "slots": 6,
        "options": unique_options(STAT_NAMES, SKILLS),
        "tagline": "Jade Luna (6 ช่อง): กำหนดค่าแต่ละช่องแยกกัน แล้วหยุดเมื่อตรงครบทุกช่องที่เปิด",
    },
    "rune": {
        "name": "Rune", "tab": "🔮 Rune · 3 ช่อง", "slots": 3,
        "options": unique_options(SKILLS, RUNE_ONLY_SKILLS),
        "tagline": "Rune (3 ช่อง): สุ่มช่อง 2 / 3 อัตโนมัติ แล้วหยุดเมื่อได้สกิลที่ต้องการ",
    },
}
PROFILES["ancient"] = {
    "name": "Ancient", "tab": "🏺 Ancient · ผลรวม 3 ช่อง", "slots": 3,
    "options": [],
    "tagline": "Ancient (3 ช่อง): อ่านค่า % ของทุกช่องมารวมกัน แล้วหยุดเมื่อผลรวมถึงเป้าหมาย",
}
PROFILES["weapon"] = {
    "name": "Weapon", "tab": "⚔ Weapon · 3 ช่อง", "slots": 3,
    "options": [],
    "tagline": "Weapon (3 แถว): เลือกนับสเตตัสได้ 3 แบบ ออกแถวไหนก็ได้ หยุดเมื่อผลรวมถึงเป้าหมาย",
}
PROFILES["clothing"] = {
    "name": "Clothing", "tab": "👕 Clothing · 3 ช่อง", "slots": 3,
    "options": [],
    "tagline": "Clothing (3 ช่อง): พิมพ์คำ + ล็อคเลข/ตั้งแต่…ขึ้นไป/ช่วงค่า และเปิดผลรวมทั้ง 3 ช่องแยกได้",
}
PROFILES["lunahat"] = {
    "name": "Luna Hat", "tab": "🎩 Luna Hat · ซ้าย/ขวา", "slots": 6, "options": [],
    "tagline": "Luna Hat (6 ช่อง): Reset แล้วอ่านทั้งฝั่งซ้าย/ขวา ตรงฝั่งไหนก็เลือกฝั่งนั้น + กด Select แล้วหยุด ไม่ตรงก็เลือกฝั่ง + Select แล้ว Reset ต่อ",
}
PROFILE_ORDER = ["jade", "lunahat", "rune", "ancient", "weapon", "clothing"]
JADE_LIKE = ("jade", "lunahat")      # โหมดที่ตรวจแบบ 'แถว i = ช่อง i' เหมือนกัน
HAT_FAIL_LABELS = [("left", "เก็บฝั่งซ้าย (ของเดิม)"), ("better", "เก็บฝั่งที่ดีกว่า"),
                   ("right", "เก็บฝั่งขวา (ใหม่)"), ("none", "ไม่เลือก · Reset ต่อเลย")]
# ไอคอน + คำอธิบายสั้นๆ ที่แสดงบนการ์ดเลือกโหมด
for _k, (_ic, _sb) in {
    "jade": ("🌙", "6 ช่อง · ตามบรรทัด"), "lunahat": ("🎩", "ซ้าย/ขวา · กด Select"),
    "rune": ("🔮", "3 ช่อง · สลับช่องได้"),
    "ancient": ("🏺", "ผลรวม % ทุกช่อง"), "weapon": ("⚔", "ผลรวมค่า 3 แถว"),
    "clothing": ("👕", "ค่า · ช่วง · ผลรวม"),
}.items():
    PROFILES[_k]["icon"], PROFILES[_k]["sub"] = _ic, _sb
SUM_PROFILES = ("ancient", "weapon")   # โหมดที่ใช้ผลรวม ไม่มีตารางเงื่อนไขรายแถว

# โหมด Auto Click: ไม่อยู่ใน PROFILE_ORDER (ไม่ใช้ OCR / ไม่ใช้ตัวตั้งค่าของ 5 โหมดแรก) แต่โชว์ในหน้า Launcher
CLICKER_KEY = "autoclick"
PROFILES[CLICKER_KEY] = {
    "name": "Auto Click", "tab": "🖱 Auto Click", "slots": 0, "options": [], "icon": "🖱",
    "sub": "คลิกหลายจุด · หลังวินโดว์",
    "tagline": "Auto Click: อัดขั้นตอนคลิกหลายจุด (เช่น + แล้วยืนยัน) แล้วคลิกซ้ำให้เอง · หลังวินโดว์ได้ · ตั้งเวลาและปุ่มลัดเอง",
}
LAUNCH_ORDER = PROFILE_ORDER + [CLICKER_KEY]


def read_last_mode():
    k = (store_get("last_mode", "last_mode.txt") or "").strip()
    return k if k in PROFILES else None


def write_last_mode(k):
    store_set("last_mode", k or "")


class DiscordStatus:
    """โชว์สถานะ Discord: กำลังเล่น BeeHappy + โหมด + เป้าหมาย + จำนวน Reset (ทุกอย่างทำในเธรดเดียว ไม่ทำให้โปรแกรมค้าง)"""
    GAP = 15          # Discord จำกัดการอัปเดตประมาณ 1 ครั้ง / 15 วินาที
    RETRY = 30        # ถ้ายังไม่ได้เปิด Discord จะลองเชื่อมต่อใหม่ทุก 30 วินาที

    def __init__(self):
        self.enabled = bool(Presence and str(DISCORD_APP_ID).strip())   # พร้อมใช้งานไหม (มีไลบรารี + มี App ID)
        self.on = True              # ผู้ใช้เปิดสถานะอยู่ไหม (สวิตช์ในโปรแกรม)
        self.detail = DISCORD_SHOW_MODE
        self.t_open = int(time.time())
        self.snap = None            # ข้อมูลล่าสุดที่อยากให้โชว์ (dict) — แทนที่ทั้งก้อนทุกครั้ง จึงปลอดภัยกับหลายเธรด
        self.sent = None
        self.rpc = None
        self.last_send = 0.0
        self.last_try = 0.0
        self.quit = threading.Event()
        self.thread = None

    def start(self):
        if not self.enabled or self.thread:
            return
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def configure(self, on, detail):
        """ตั้งค่าจากสวิตช์ในโปรแกรม: on = เปิด/ปิดสถานะ, detail = โชว์โหมดและรายละเอียด"""
        self.on, self.detail = bool(on), bool(detail)
        self.sent = None                # ให้ส่งใหม่ทันทีตามค่าล่าสุด
        if self.on:
            self.last_try = 0.0
            self.start()

    def status_text(self):
        if Presence is None:
            return "ยังไม่ได้ติดตั้ง pypresence"
        if not str(DISCORD_APP_ID).strip():
            return "ยังไม่ได้ใส่ DISCORD_APP_ID ในโค้ด"
        if not self.on:
            return "ปิดอยู่"
        return "✓ เชื่อมต่อ Discord แล้ว" if self.rpc else "รอ Discord… (เปิดแอป Discord ไว้ที่เครื่องนี้)"

    def set(self, mode_key, state="idle", target=None):
        """เปลี่ยนโหมด/สถานะ (เรียกได้ทุกที่ ไม่บล็อก) state: idle / running / found / stopped"""
        if not self.enabled:
            return
        old = self.snap or {}
        keep = old.get("mode") == mode_key and state != "idle"      # โหมดเดิม + ไม่ใช่การรีเซ็ต -> เก็บค่าเดิมไว้
        ts = self.t_open if state == "idle" else (old.get("ts") if state == "running" and old.get("state") == "running" and keep else None)
        if state == "running" and not ts:
            ts = int(time.time())
        self.snap = {"mode": mode_key, "state": state, "ts": ts,
                     "target": target if target is not None else (old.get("target") if keep else ""),
                     "n": old.get("n", 0) if keep and state != "running" else 0,
                     "best": old.get("best") if keep and state != "running" else None,
                     "goal": old.get("goal") if keep and state != "running" else None,
                     "summed": old.get("summed", False) if keep and state != "running" else False}
        if state == "running" and target is None and keep:
            self.snap["target"] = old.get("target", "")
        self.start()

    def progress(self, n, best, goal, summed):
        """อัปเดตจำนวนรอบ Reset และคะแนนดีที่สุด (เรียกทุกรอบได้ ตัวส่งจริงจะหน่วงเอง)"""
        if not self.enabled or not self.snap:
            return
        d = dict(self.snap)
        d.update(n=n, best=best, goal=goal, summed=summed)
        self.snap = d

    def _texts(self, d):
        mode = d["mode"]
        name = PROFILES.get(mode, {}).get("name", mode)
        icon = PROFILES.get(mode, {}).get("icon", "")
        if not self.detail:
            return "กำลังใช้งานโปรแกรม", None, f"{APP_NAME} v{APP_VERSION}"
        head = f"{icon} {name}".strip()
        tgt = d.get("target") or ""
        n, best, goal = d.get("n") or 0, d.get("best"), d.get("goal")
        if best is None:
            score = ""
        elif d.get("summed"):
            score = f"ดีสุด {fmt_num(best)}" + (f"/{fmt_num(goal)}" if goal else "")
        else:
            score = f"ดีสุด {int(best)}" + (f"/{int(goal)}" if goal else "")
        st = d["state"]
        if st == "running":
            details = f"{head} · กำลังสุ่ม · Reset {n} ครั้ง"
            state = " · ".join(x for x in ((f"เป้า: {tgt}" if tgt else ""), score) if x) or "เริ่มสุ่มแล้ว"
        elif st == "found":
            details = f"{head} · ได้ค่าที่ต้องการแล้ว ✅"
            state = f"Reset ทั้งหมด {n} ครั้ง" + (f" · เป้า: {tgt}" if tgt else "")
        elif st == "stopped":
            details = f"{head} · หยุดแล้ว"
            state = " · ".join(x for x in ((f"Reset {n} ครั้ง" if n else ""), score, (f"เป้า: {tgt}" if tgt else "")) if x) or "พร้อมใช้งาน"
        else:
            details, state = head, "พร้อมใช้งาน"
        large = f"{APP_NAME} v{APP_VERSION}" + (f" · เป้า: {tgt}" if tgt else "")
        return details[:120], state[:120], large[:120]

    def close(self):
        self.quit.set()
        r, self.rpc = self.rpc, None
        try:
            if r:
                r.clear()
                r.close()
        except Exception:
            pass

    def _drop(self):
        try:
            if self.rpc:
                self.rpc.close()
        except Exception:
            pass
        self.rpc, self.sent = None, None

    def _worker(self):
        try:
            asyncio.set_event_loop(asyncio.new_event_loop())   # pypresence ต้องมี event loop ในเธรดนี้
        except Exception:
            pass
        while not self.quit.wait(1.0):
            try:
                now = time.time()
                if not self.on:                 # ผู้ใช้ปิดสถานะ: ล้างสถานะออกจาก Discord แล้วเงียบ
                    if self.rpc:
                        try:
                            self.rpc.clear()
                            self.rpc.close()
                        except Exception:
                            pass
                        self.rpc, self.sent = None, None
                    continue
                if not self.rpc:
                    if now - self.last_try < self.RETRY:
                        continue
                    self.last_try = now
                    try:
                        r = Presence(str(DISCORD_APP_ID).strip())
                        r.connect()
                        self.rpc = r
                    except Exception:
                        self.rpc = None    # ยังไม่ได้เปิด Discord แอป: รอลองใหม่
                        continue
                want = self.snap
                if not want or want == self.sent or now - self.last_send < self.GAP:
                    continue
                details, state, large = self._texts(want)
                kw = dict(details=details, large_image=DISCORD_ART_KEY, large_text=large)
                if state:
                    kw["state"] = state
                if want.get("ts"):
                    kw["start"] = want["ts"]
                self.rpc.update(**kw)
                self.sent, self.last_send = want, time.time()
            except Exception:
                self._drop()    # Discord ถูกปิดกลางทาง -> เชื่อมต่อใหม่รอบถัดไป


discord = DiscordStatus()

FUZZY_THRESHOLD = 0.85   # ความคล้ายขั้นต่ำเมื่อ OCR อ่านชื่อสกิลเพี้ยนเล็กน้อย (0-1)

CMP_LABELS = {"=": "ตรงเป๊ะ", ">=": "ขึ้นไป (≥)"}
# Clothing: ค่าของแต่ละเป้าหมาย = ล็อคเลข (ตรงเป๊ะ) หรือ ตั้งแต่เลขนั้นขึ้นไป (ใส่ 'ถึง' เพื่อจำกัดเป็นช่วง)
CLOTHING_CMP_LABELS = {"=": "ล็อคเลข (ตรงเป๊ะ)", ">=": "ตั้งแต่…ขึ้นไป"}
# Clothing: เมื่อเปิดผลรวมพร้อมกับเงื่อนไขรายเป้าหมาย จะรวมกันอย่างไร
COMBINE_LABELS = {"any": "ผ่านอย่างใดอย่างหนึ่งก็หยุด", "all": "ต้องผ่านทั้ง 2 อย่างพร้อมกัน"}
GOAL_LABELS = {
    "all": "ได้ครบทุกเป้าหมาย (คนละช่อง)",
    "any": "ได้เป้าหมายใดอย่างหนึ่งก็พอ",
}
# Clothing มีตัวเลือกเพิ่ม: ได้ 2 ใน 3 เป้าหมาย (เป้าหมายไปออกบรรทัดไหนก็ได้ คนละบรรทัด)
CLOTHING_GOAL_LABELS = {
    "any": GOAL_LABELS["any"],
    "two": "ได้ 2 ใน 3 เป้าหมาย (บรรทัดไหนก็ได้)",
    "all": GOAL_LABELS["all"],
}
UNREADABLE_LABELS = {"stop": "หยุดและแจ้งเตือน (ปลอดภัย)", "skip": "ข้ามแล้วสุ่มต่อ"}


def new_target():
    return {"on": False, "keywords": "", "cmp": "=", "value": "", "max": ""}


DEFAULT_COMMON = {
    "mode": "screen",
    "click_hold": 0.04,
    "settle": 0.5,
    "min_wait": 0.4,
    "max_wait": 1.5,
    "max_resets": 3000,
    "on_unreadable": "stop",
    "show_raw": True,
    "tesseract_path": "",
    "sound_on": True,
    "volume": 70,
    "discord_on": True,        # เปิด/ปิดสถานะ Discord
    "discord_detail": True,    # โชว์โหมด + เป้าหมาย + จำนวน Reset (ปิด = โชว์แค่ "กำลังใช้งานโปรแกรม")
}


# พรีเซ็ตความเร็วตาม FPS ของเกม: (กดค้างปุ่ม, รอให้ภาพนิ่ง, รออย่างน้อย, รอนานสุด) หน่วยวินาที
# FPS ต่ำ = เฟรมยาว ต้องกดค้างนานขึ้นกันเกมพลาดการกด และรอภาพนิ่งนานขึ้นกันอ่านผิดตอนเกมกระตุก
# FPS สูง = เฟรมสั้น กดและรอสั้นลงได้ (ค่าเหล่านี้เป็นค่าเริ่มต้นที่ปลอดภัย ปรับต่อเองได้ในช่องข้างล่าง)
SPEED_PRESETS = {
    "30 FPS":  (0.080, 0.60, 0.50, 2.0),
    "60 FPS":  (0.040, 0.50, 0.40, 1.5),
    "90 FPS":  (0.030, 0.40, 0.35, 1.5),
    "120 FPS": (0.025, 0.30, 0.30, 1.5),
    "144 FPS": (0.020, 0.25, 0.25, 1.5),
    "165 FPS": (0.020, 0.22, 0.22, 1.5),
    "180 FPS": (0.020, 0.20, 0.20, 1.5),
    "240 FPS": (0.015, 0.15, 0.15, 1.5),
}
SPEED_CUSTOM = "กำหนดเอง"
SPEED_KEYS = ("click_hold", "settle", "min_wait", "max_wait")


def monitor_hz():
    """ความถี่ของจอหลักตอนนี้ (Hz) หรือ None ถ้าอ่านไม่ได้"""
    try:
        hz = int(win32api.EnumDisplaySettings(None, -1).DisplayFrequency)
        return hz if hz > 1 else None
    except Exception:
        return None


# ค่าเริ่มต้นของ Jade Luna: ว่างทั้งหมด (ไม่ล็อกค่าใดไว้ให้) ต้องการเช็กบรรทัดไหน ให้ติ๊กแล้วใส่คำและ/หรือค่าตัวเลขเอง
# ถ้าอยากตั้งค่าเริ่มต้นเอง ใส่ {ลำดับแถว (เริ่มที่ 0): "ค่า"} เช่น {2: "80", 4: "100"}
JADE_PRESET = {}
JADE_PRESET_KEYWORDS = ""
PRESET_VERSION = 3
# ค่าเริ่มต้นเวอร์ชันก่อนหน้า (ที่เคยใส่ให้) ถ้าไฟล์ตั้งค่ายังเป็นชุดนี้เป๊ะๆ จะล้างให้ว่างอัตโนมัติ 1 ครั้ง
OLD_PRESETS = [
    [(2, "2nd|Spec", "=", "80"), (4, "2nd|Spec", "=", "100"), (5, "2nd|Spec", "=", "150")],
    [(2, "", "=", "80"), (4, "", "=", "100"), (5, "", "=", "150")],
]


# Weapon: สเตตัสที่เลือกนับได้ (สลับไปมาได้) แต่ละอันมี 'ค่าที่เป็นไปได้ต่อแถว' และผลรวมเป้าหมายเป็นของตัวเอง
#   loose=True  : ชื่ออ่านเพี้ยนหนัก ถ้าเจอคำเด่นคำใดคำหนึ่งของชื่อ ก็ถือว่าเป็นสเตตัสนี้ (พฤติกรรมเดิมของ Ancient Power Skill ATK)
#   loose=False : ต้องเจอคำเด่นครบทุกคำ กันไปนับแถวของสเตตัสอื่นที่ชื่อคล้ายกัน (เช่น Magic ATK, Physical ATK)
WEAPON_STATS = {
    "Ancient Power Skill ATK": {"valid": "100,150,200,250,300", "target": "300", "loose": True},
    "Physical/Magic ATK": {"valid": "3,4,5,6,8", "target": "20", "loose": False},
    # "ATK +300% for Dreamy Dragon Jade skill to be ..." ต้องเจอทั้ง Dreamy และ Dragon (loose=False) กันไปนับสเตตัสอื่น
    "Dreamy Dragon Jade Skill ATK": {"valid": "100,150,200,250,300,350", "target": "300", "loose": False},
}
WEAPON_STAT_ORDER = list(WEAPON_STATS)


def weapon_stat_defaults(name):
    d = WEAPON_STATS.get(name) or WEAPON_STATS[WEAPON_STAT_ORDER[0]]
    return {"target_sum": d["target"], "cmp": ">=", "valid_values": d["valid"]}


def default_profile(key):
    p = {"btn": None, "confirm": None, "region": None,
         "btn_rel": None, "confirm_rel": None, "region_rel": None,     # พิกัดเทียบกับหน้าต่างเกม (ใช้ในโหมดหลังวินโดว์)
         "total_slots": PROFILES[key]["slots"],
         "targets": [] if key in SUM_PROFILES else [new_target() for _ in range(PROFILES[key]["slots"])]}
    if key == "jade":
        for idx, val in JADE_PRESET.items():
            p["targets"][idx] = {"on": True, "keywords": JADE_PRESET_KEYWORDS, "cmp": "=", "value": val}
    if key == "lunahat":
        p.update({"region_l": None, "region_l_rel": None,       # กรอบฝั่งซ้าย (Pre-changes) · ส่วน region = ฝั่งขวา (Post-changes)
                  "pick_l": None, "pick_l_rel": None,           # จุดคลิกเลือกฝั่งซ้าย / ขวา
                  "pick_r": None, "pick_r_rel": None,
                  "select": None, "select_rel": None,           # ปุ่ม Select
                  "on_fail": "left"})                           # ถ้ารอบนี้ยังไม่ตรง: left / better / right / none
    if key == "rune":
        p.update({"search_slots": "2,3", "goal": "all"})
    if key == "clothing":
        p.update({"search_slots": "1,2,3", "goal": "any",
                  "sum_on": False, "sum_target": "200", "sum_cmp": ">=", "sum_kw": "", "combine": "any"})
    if key == "ancient":
        p.update({"target_sum": "50", "cmp": ">=", "min_each": "", "row_min": "1", "row_max": "30"})
    if key == "weapon":
        first = WEAPON_STAT_ORDER[0]
        p.update({"stat_name": first, **weapon_stat_defaults(first),     # ค่าที่ใช้อยู่ตอนนี้ = ของสเตตัสที่เลือก
                  "per_stat": {n: weapon_stat_defaults(n) for n in WEAPON_STAT_ORDER}})   # ค่าที่จำไว้แยกรายสเตตัส
    return p



# ---------------------------------------------------------------- เอนจิน (ใช้ชุดเดิม)
def log_tag(msg):
    """เลือกสีของข้อความใน log"""
    if "✅" in msg or "] ✓" in msg:
        return "ok"
    if "] ✗" in msg:
        return "dim"
    if msg.startswith("⚠") or "ผิดพลาด" in msg or "ไม่สำเร็จ" in msg or "ไม่ได้" in msg:
        return "warn"
    if msg.startswith("---") or msg.startswith("=>") or msg.startswith("ℹ"):
        return "info"
    return ""


def is_admin():
    """โปรแกรมนี้รันด้วยสิทธิ์ Administrator อยู่หรือไม่ (Windows)"""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def is_access_denied(e):
    """ข้อผิดพลาดแบบ 'Access is denied' (รหัส 5) เช่น ส่งคลิกเข้าเกมที่รันสิทธิ์สูงกว่าไม่ได้"""
    try:
        if getattr(e, "args", None) and e.args[0] == 5:
            return True
    except Exception:
        pass
    return "access is denied" in str(e).lower()


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- ไฟล์ประกอบ (GIF / ไอคอน)
def res_path(name):
    """หาไฟล์ที่แถมมา ทั้งตอนรันจาก .py และตอนเป็น .exe (PyInstaller)"""
    cands = []
    if getattr(sys, "frozen", False):
        cands.append(os.path.join(getattr(sys, "_MEIPASS", APP_DIR), name))
    cands += [os.path.join(APP_DIR, name), os.path.join(os.path.dirname(os.path.abspath(__file__)), name)]
    for p in cands:
        if os.path.exists(p):
            return p
    return None


# ---------------------------------------------------------------- อัปเดตอัตโนมัติ
def _ver(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:4]) or (0,)


def fetch_update_info(timeout=8):
    """อ่าน version.json จาก UPDATE_URL คืน dict ถ้ามีเวอร์ชันใหม่กว่า, ไม่งั้น None (ผิดพลาด -> raise)"""
    req = urllib.request.Request(UPDATE_URL, headers={"User-Agent": APP_NAME + "/" + APP_VERSION, "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        info = json.loads(r.read().decode("utf-8-sig"))
    if not info.get("url") or not info.get("version"):
        raise ValueError("version.json ไม่ถูกต้อง")
    return info if _ver(info["version"]) > _ver(APP_VERSION) else None


def download_update(info):
    """โหลดไฟล์ .exe ใหม่มาไว้ข้างโปรแกรม แล้วตรวจ sha256 (ถ้ามีใน version.json)"""
    dest = os.path.join(APP_DIR, APP_NAME + "_update.exe")
    req = urllib.request.Request(info["url"], headers={"User-Agent": APP_NAME + "/" + APP_VERSION})
    h = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            f.write(chunk)
            h.update(chunk)
    want = str(info.get("sha256", "")).strip().lower()
    if want and h.hexdigest() != want:
        os.remove(dest)
        raise ValueError("ไฟล์ที่โหลดมาไม่ตรงกับค่า sha256 (ไฟล์เสียหรือถูกเปลี่ยน)")
    if os.path.getsize(dest) < 1024 * 1024:
        os.remove(dest)
        raise ValueError("ไฟล์ที่โหลดมาเล็กผิดปกติ")
    return dest


def apply_update(new_path):
    """สั่งให้สคริปต์เล็กๆ รอโปรแกรมปิด -> ทับ .exe เดิมด้วยตัวใหม่ -> เปิดโปรแกรมใหม่ (ใช้ได้เฉพาะตอนเป็น .exe)"""
    exe = sys.executable
    bat = os.path.join(APP_DIR, APP_NAME + "_updater.bat")
    with open(bat, "w", encoding="mbcs", errors="replace") as f:
        f.write("@echo off\r\n"
                "set N=0\r\n"
                ":retry\r\n"
                "timeout /t 1 /nobreak >nul\r\n"
                f'move /y "{new_path}" "{exe}" >nul 2>&1\r\n'
                "if not errorlevel 1 goto done\r\n"
                "set /a N+=1\r\n"
                "if %N% LSS 30 goto retry\r\n"
                "exit /b 1\r\n"
                ":done\r\n"
                "set PYINSTALLER_RESET_ENVIRONMENT=1\r\n"
                f'start "" "{exe}"\r\n'
                '(goto) 2>nul & del "%~f0"\r\n')
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)
    # ตัวแปร _PYI* ของ PyInstaller ห้ามส่งต่อไปให้ .exe ตัวใหม่ ไม่งั้นจะขึ้น "Security validation failure ... onefile parent process"
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("_PYI") and k.upper() != "_MEIPASS2"}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    subprocess.Popen(["cmd", "/c", bat], creationflags=flags, close_fds=True, cwd=APP_DIR, env=env)


# ---------------------------------------------------------------- บันทึก error (กัน "เปิดไม่ขึ้นเฉยๆ" ตอนเป็น .exe ที่ไม่มีหน้าจอ console)
ERROR_LOG = os.path.join(DATA_DIR, APP_NAME + "_error.log")
_ERR_SHOWN = [False]


def _write_error(text):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write("\n[%s] v%s\n%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), APP_VERSION, text))
    except Exception:
        pass


def log_error(where=""):
    _write_error(where + "\n" + traceback.format_exc())


def _report_cb(self, exc, val, tb):
    """ข้อผิดพลาดในปุ่ม/เมนูต่างๆ: บันทึกลงไฟล์ + แจ้งให้เห็น (แจ้งครั้งเดียว ไม่เด้งรัวๆ)"""
    _write_error("".join(traceback.format_exception(exc, val, tb)))
    if not _ERR_SHOWN[0]:
        _ERR_SHOWN[0] = True
        try:
            messagebox.showerror(APP_NAME, "เกิดข้อผิดพลาด: %s\n\nบันทึกรายละเอียดไว้ที่\n%s" % (val, ERROR_LOG), parent=self)
        except Exception:
            pass


tk.Tk.report_callback_exception = _report_cb


def fatal_box(msg):
    """แสดงข้อความ error โดยไม่ต้องมีหน้าต่างหลัก"""
    try:
        r = tk.Tk()
        r.withdraw()
        messagebox.showerror(APP_NAME, msg, parent=r)
        r.destroy()
    except Exception:
        pass


def restart_app(extra=""):
    """ปิดแล้วเปิดโปรแกรมใหม่ ผ่านสคริปต์เล็กๆ เพื่อไม่ให้ชนกับ onefile ตัวเก่า (extra = อาร์กิวเมนต์เพิ่ม เช่น --launcher)"""
    frozen = getattr(sys, "frozen", False)
    cmd = f'start "" "{sys.executable}"' if frozen else f'start "" "{sys.executable}" "{os.path.abspath(__file__)}"'
    if extra:
        cmd += " " + extra
    bat = os.path.join(APP_DIR, APP_NAME + "_restart.bat")
    with open(bat, "w", encoding="mbcs", errors="replace") as f:
        f.write("@echo off\r\ntimeout /t 2 /nobreak >nul\r\nset PYINSTALLER_RESET_ENVIRONMENT=1\r\n" + cmd + "\r\n"
                '(goto) 2>nul & del "%~f0"\r\n')
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("_PYI") and k.upper() != "_MEIPASS2"}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    subprocess.Popen(["cmd", "/c", bat], creationflags=flags, close_fds=True, cwd=APP_DIR, env=env)


def load_gif(path, base=300):
    """อ่านทุกเฟรมของ GIF (โปร่งใส) ย่อเก็บไว้ที่ขนาดฐาน คืน ([เฟรม RGBA], หน่วงต่อเฟรม ms)"""
    frames, delays = [], []
    if not path:
        return frames, 200
    try:
        im = Image.open(path)
        resample = getattr(Image, "Resampling", Image).LANCZOS
        for fr in ImageSequence.Iterator(im):
            rgba = fr.convert("RGBA")
            frames.append(rgba.resize((base, base), resample))
            delays.append(int(fr.info.get("duration", im.info.get("duration", 200))) or 200)
    except Exception:
        return [], 200
    return frames, max(60, min(delays) if delays else 200)


def tk_frames(frames, size, bg=None):
    """แปลงเฟรมเป็นภาพสำหรับ Tk ถ้าใส่ bg จะแปะลงบนสีพื้นนั้น (เนียนกับกรอบ) ถ้าไม่ใส่จะคงความโปร่งใส"""
    resample = getattr(Image, "Resampling", Image).LANCZOS
    out = []
    for f in frames:
        im = f.resize((size, size), resample)
        if bg:
            canvas = Image.new("RGBA", im.size, hex_to_rgb(bg) + (255,))
            canvas.alpha_composite(im)
            im = canvas.convert("RGB")
        out.append(ImageTk.PhotoImage(im))
    return out


# ---------------------------------------------------------------- Tesseract
def find_tesseract(custom=""):
    cands = []
    if getattr(sys, "frozen", False):
        cands.append(os.path.join(getattr(sys, "_MEIPASS", APP_DIR), "Tesseract-OCR", "tesseract.exe"))
    cands += [
        os.path.join(APP_DIR, "Tesseract-OCR", "tesseract.exe"),
        custom,
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expanduser(r"~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    for p in cands:
        if p and os.path.exists(p):
            pytesseract.pytesseract.tesseract_cmd = p
            d = os.path.join(os.path.dirname(p), "tessdata")
            if os.path.isdir(d):
                os.environ["TESSDATA_PREFIX"] = d
            return p
    return None


# ---------------------------------------------------------------- จับภาพ / คลิก
def grab_window(hwnd):
    """จับภาพเฉพาะส่วนในหน้าต่าง (client) แม้ถูกหน้าต่างอื่นทับอยู่ ด้วย PrintWindow"""
    l, t, r, b = win32gui.GetClientRect(hwnd)
    w, h = r - l, b - t
    if w <= 0 or h <= 0:
        raise RuntimeError("หน้าต่างเกมถูกย่อหรือมีขนาดเป็น 0 (ห้ามย่อหน้าต่างเกมในโหมดหลังวินโดว์)")
    hwnd_dc = win32gui.GetWindowDC(hwnd)
    mfc = win32ui.CreateDCFromHandle(hwnd_dc)
    save = mfc.CreateCompatibleDC()
    bmp = win32ui.CreateBitmap()
    bmp.CreateCompatibleBitmap(mfc, w, h)
    save.SelectObject(bmp)
    ctypes.windll.user32.PrintWindow(hwnd, save.GetSafeHdc(), 3)  # 1=CLIENTONLY | 2=RENDERFULLCONTENT
    bits = bmp.GetBitmapBits(True)
    img = np.frombuffer(bits, dtype=np.uint8).reshape(h, w, 4)[:, :, :3].copy()
    win32gui.DeleteObject(bmp.GetHandle())
    save.DeleteDC()
    mfc.DeleteDC()
    win32gui.ReleaseDC(hwnd, hwnd_dc)
    return img


class Grabber:
    def __init__(self, mode, hwnd=None):
        self.mode, self.hwnd = mode, hwnd
        self.sct = None
        if mode == "screen":
            self.sct = mss.MSS() if hasattr(mss, "MSS") else mss.mss()

    def close(self):
        if self.sct:
            self.sct.close()

    def grab(self, rect):
        if self.mode == "screen":
            return np.array(self.sct.grab(rect))[:, :, :3]
        full = grab_window(self.hwnd)
        H, W = full.shape[:2]
        l = max(0, min(int(rect["left"]), W - 1))
        t = max(0, min(int(rect["top"]), H - 1))
        return full[t:t + int(rect["height"]), l:l + int(rect["width"])]


def do_click(mode, hwnd, point, hold):
    x, y = int(point[0]), int(point[1])
    if mode == "screen":
        pyautogui.moveTo(x, y)
        pyautogui.mouseDown(button="left")
        time.sleep(hold)
        pyautogui.mouseUp(button="left")
    else:
        lp = win32api.MAKELONG(x, y)
        win32gui.PostMessage(hwnd, WM_MOUSEMOVE, 0, lp)
        time.sleep(0.02)
        win32gui.PostMessage(hwnd, WM_LBUTTONDOWN, MK_LBUTTON, lp)
        time.sleep(hold)
        win32gui.PostMessage(hwnd, WM_LBUTTONUP, 0, lp)


# ---------------------------------------------------------------- อ่านข้อความ
def preprocess(img, thr=140):
    """ภาพเทา -> ขยาย 2 เท่า -> ขาวดำ (ตัวอักษรดำบนพื้นขาว) + เติมขอบขาว กันตัวอักษรชิดขอบกรอบแล้วอ่านเพี้ยน
    thr = ตัวเลขเกณฑ์ (0-255) หรือ "otsu" ให้คำนวณเกณฑ์เอง"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    if thr == "otsu":
        _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    else:
        _, bw = cv2.threshold(gray, thr, 255, cv2.THRESH_BINARY_INV)
    return cv2.copyMakeBorder(bw, 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=255)


def ocr_data(bw):
    return pytesseract.image_to_data(bw, config="--psm 6", output_type=pytesseract.Output.DICT)


def _words(data):
    """คืน list ของ (block, par, line, top, height, left, text) ที่อ่านได้จริง"""
    out = []
    for i, t in enumerate(data["text"]):
        t = t.strip()
        try:
            conf = float(data["conf"][i])
        except (TypeError, ValueError):
            conf = -1
        if not t or conf < 0:
            continue
        out.append((data["block_num"][i], data["par_num"][i], data["line_num"][i],
                    data["top"][i], data["height"][i], data["left"][i], t))
    return out


def group_boxes(data):
    """จัดกลุ่มข้อความเป็น 'รายการสเตตัส' ตามระยะห่างแนวตั้ง (รายการที่ขึ้นบรรทัดใหม่จะรวมกัน)
    คืน list ของ {text, top, bottom} (พิกัดบนภาพที่ผ่าน preprocess แล้ว)"""
    groups = {}
    for blk, par, ln, top, hgt, left, t in _words(data):
        g = groups.setdefault((blk, par, ln), {"top": top, "bottom": top + hgt, "words": []})
        g["top"] = min(g["top"], top)
        g["bottom"] = max(g["bottom"], top + hgt)
        g["words"].append((left, t))

    rows = sorted(groups.values(), key=lambda g: g["top"])
    if not rows:
        return []
    med_h = float(np.median([r["bottom"] - r["top"] for r in rows]))
    out, prev_bottom = [], None
    for r in rows:
        text = " ".join(w for _, w in sorted(r["words"]))
        if prev_bottom is not None and (r["top"] - prev_bottom) <= 0.7 * med_h:
            out[-1]["text"] += " " + text
            out[-1]["bottom"] = max(out[-1]["bottom"], r["bottom"])
        else:
            out.append({"text": text, "top": r["top"], "bottom": r["bottom"]})
        prev_bottom = max(prev_bottom or 0, r["bottom"])
    for o in out:
        o["text"] = re.sub(r"\s+", " ", o["text"]).strip()
    return out


def group_entries(data):
    return [o["text"] for o in group_boxes(data)]


def read_entries(img, thr=140):
    """OCR แล้วจัดกลุ่มข้อความเป็น 'รายการสเตตัส'"""
    return group_entries(ocr_data(preprocess(img, thr)))


READ_THRESHOLDS = (140, "otsu", 115, 170, 100, 85, 70, 55)   # เกณฑ์แสง: ท้ายๆ ไว้อ่านตัวอักษรจาง (เช่น แถวที่กำลังเฟดเข้า)
CONF_OK = 85      # ความมั่นใจของ OCR (0-100) ขั้นต่ำของทุกช่อง ถึงจะถือว่าอ่านชัดพอ ไม่ต้องลองเกณฑ์อื่นเพิ่ม
CONF_MIN = 55     # ถ้าอ่านได้ข้อความตรงกันจากสองเกณฑ์แสง ความมั่นใจขั้นต่ำที่ยอมรับ


def group_boxes_conf(data):
    """เหมือน group_boxes แต่เก็บค่าความมั่นใจของ OCR (conf เฉลี่ยของคำในกล่อง) ไว้ด้วย"""
    groups = {}
    for i, t in enumerate(data["text"]):
        t = t.strip()
        try:
            conf = float(data["conf"][i])
        except (TypeError, ValueError):
            conf = -1
        if not t or conf < 0:
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        top, hgt, left = data["top"][i], data["height"][i], data["left"][i]
        g = groups.setdefault(key, {"top": top, "bottom": top + hgt, "words": [], "confs": []})
        g["top"] = min(g["top"], top)
        g["bottom"] = max(g["bottom"], top + hgt)
        g["words"].append((left, t))
        g["confs"].append(conf)
    rows = sorted(groups.values(), key=lambda g: g["top"])
    if not rows:
        return []
    med_h = float(np.median([r["bottom"] - r["top"] for r in rows]))
    out, prev_bottom = [], None
    for r in rows:
        text = " ".join(w for _, w in sorted(r["words"]))
        if prev_bottom is not None and (r["top"] - prev_bottom) <= 0.7 * med_h:
            out[-1]["text"] += " " + text
            out[-1]["bottom"] = max(out[-1]["bottom"], r["bottom"])
            out[-1]["confs"] += r["confs"]
        else:
            out.append({"text": text, "top": r["top"], "bottom": r["bottom"], "confs": list(r["confs"])})
        prev_bottom = max(prev_bottom or 0, r["bottom"])
    for o in out:
        o["text"] = re.sub(r"\s+", " ", o["text"]).strip()
        o["conf"] = float(np.mean(o.pop("confs")))
    return out


def fit_rows(boxes, total, height):
    """จัดกล่องข้อความให้ตรงกับจำนวนช่องจริง โดยดูจังหวะระยะห่างระหว่างช่อง (ช่องในเกมเรียงห่างเท่าๆ กัน)
    คืน dict {slots (กล่องของแต่ละช่อง ช่องที่ขาดเป็น None), slot_c, base} หรือ None ถ้าจัดให้เข้าจังหวะไม่ได้"""
    boxes = sorted([b for b in boxes if len(b["text"]) >= 4], key=lambda b: b["top"])
    if len(boxes) > total:            # เศษข้อความ/ไอคอนที่หลุดมา: เก็บเฉพาะกล่องที่ข้อความยาวสุด
        keep = sorted(sorted(range(len(boxes)), key=lambda i: -len(boxes[i]["text"]))[:total])
        boxes = [boxes[i] for i in keep]
    if len(boxes) < 2:
        return None
    c = [(b["top"] + b["bottom"]) / 2.0 for b in boxes]
    d = np.diff(c)
    base = float(np.median(d[d < 1.4 * d.min()]))
    if base <= 0:
        return None
    idx = [0]
    for dist in d:
        k = int(round(dist / base))
        if k < 1 or abs(dist / base - k) > 0.35:
            return None               # ระยะห่างไม่เป็นจังหวะเดียวกัน (เช่น รวมแถวผิด หรือแตกแถวผิด)
        idx.append(idx[-1] + k)
    span = idx[-1] + 1
    if span > total:
        return None
    miss = total - span
    lead = 0
    if miss:
        top_free = (c[0] - 12.0 - 0.5 * base) / base
        bot_free = ((height - 12.0) - c[-1] - 0.5 * base) / base
        if top_free >= 0.7 and bot_free >= 0.7:
            return None               # ขาดแถวหัว/ท้ายแต่ไม่รู้ว่าฝั่งไหน
        lead = miss if top_free >= 0.7 else 0
    slots = [None] * total
    for j, i in enumerate(idx):
        slots[lead + i] = boxes[j]
    return {"slots": slots, "slot_c": [c[0] + (s_ - lead) * base for s_ in range(total)], "base": base}


def _norm_text(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def read_rows(img, total):
    """อ่านรายการสเตตัสให้ครบจำนวนช่อง คืน list ยาว total (ช่องที่อ่านไม่ได้เป็น "") หรือ None
    1) อ่านด้วยเกณฑ์แสงปกติ ถ้าได้ครบทุกช่องและ OCR มั่นใจมาก ก็จบทันที (เร็ว)
    2) ไม่งั้นลองเกณฑ์แสงอื่นเพิ่ม (รวมเกณฑ์ต่ำสำหรับตัวอักษรจาง) ตรวจจังหวะระยะห่างช่อง
       จบเมื่อสองเกณฑ์ให้ข้อความตรงกันทั้งหมด หรือเลือกข้อความที่ดีที่สุดของแต่ละช่อง / เติมช่องที่หายจากเกณฑ์อื่น"""
    cands = [[] for _ in range(total)]        # ต่อช่อง: [(conf, text)]
    pool, base_ref, soft, seen = [], None, None, set()
    for thr in READ_THRESHOLDS:
        bw = preprocess(img, thr)
        boxes = group_boxes_conf(ocr_data(bw))
        pool.extend(boxes)
        r = fit_rows(boxes, total, bw.shape[0])
        if r is None:
            if soft is None:
                texts = [b["text"] for b in boxes]
                if len(texts) == total:
                    soft = texts
            continue
        base_ref = base_ref or r
        for s_, b in enumerate(r["slots"]):
            if b is not None:
                cands[s_].append((b["conf"], b["text"]))
        if all(b is not None for b in r["slots"]):
            texts = [b["text"] for b in r["slots"]]
            confs = [b["conf"] for b in r["slots"]]
            if min(confs) >= CONF_OK:
                return texts
            key = tuple(_norm_text(t) for t in texts)
            if key in seen and min(confs) >= CONF_MIN:     # สองเกณฑ์อ่านได้ตรงกันทุกช่อง
                return texts
            seen.add(key)
    if base_ref is None:
        return soft
    out = []
    for s_ in range(total):
        c_list = list(cands[s_])
        if not c_list:                        # ช่องที่ขาด: หาจากกล่องของเกณฑ์อื่นที่อยู่ตรงตำแหน่งช่อง
            c_list = [(b["conf"], b["text"]) for b in pool if len(b["text"]) >= 4
                      and abs((b["top"] + b["bottom"]) / 2.0 - base_ref["slot_c"][s_]) <= 0.4 * base_ref["base"]]
        if not c_list:
            out.append("")
            continue
        # ข้อความที่ตรงกันจากหลายเกณฑ์ได้แต้มเพิ่ม เลือกอันที่คะแนนสูงสุด
        def score(item):
            conf, text = item
            return conf + 12 * sum(1 for _, t in c_list if _norm_text(t) == _norm_text(text))
        out.append(max(c_list, key=score)[1])
    return out


def percent_tokens(data):
    """หาเฉพาะตัวเลขที่ตามด้วย % (เช่น '14%' หรือ '14' กับ '%' แยกกัน) คืน [(ตำแหน่งแนวตั้ง, ค่า, ความสูง)]
    ไม่สนว่าคำอื่นในแถวจะถูกอ่านเพี้ยนแค่ไหน"""
    words = sorted(_words(data), key=lambda w: (w[3], w[5]))
    found = []
    for k, (blk, par, ln, top, hgt, left, t) in enumerate(words):
        m = re.search(r"(\d+(?:\.\d+)?)\s*%", t)
        if m:
            found.append((top, float(m.group(1)), hgt))
        elif t == "%" and k > 0:
            m2 = re.fullmatch(r"\D*(\d+(?:\.\d+)?)\D*", words[k - 1][6])
            if m2 and abs(words[k - 1][3] - top) < max(hgt, 8):
                found.append((words[k - 1][3], float(m2.group(1)), hgt))
    if not found:
        return []
    med_h = float(np.median([h for _, _, h in found])) or 10.0
    rows, last_top = [], None
    for top, val, h in sorted(found):
        if last_top is not None and top - last_top < med_h * 0.9:
            continue                      # % ซ้ำในแถวเดียวกัน
        rows.append(val)
        last_top = top
    return rows


def row_reocr(img, top, bottom, lo, hi):
    """อ่านซ้ำเฉพาะแถวเดียว (ครอปทั้งแถว) ด้วยหลายวิธี แล้วโหวตค่า % ที่ตรงกันอย่างน้อย 2 วิธี"""
    H = img.shape[0]
    y0 = max(0, int((top - 12) / 2) - 5)
    y1 = min(H, int((bottom - 12) / 2) + 5)
    crop = img[y0:y1]
    if crop.size == 0:
        return None
    votes = {}
    for g in (cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), crop.max(axis=2)):
        for sc in (3, 2):
            big = cv2.resize(g, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
            for thr in (140, "otsu", 110, 180):
                if thr == "otsu":
                    _, bw = cv2.threshold(big, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
                else:
                    _, bw = cv2.threshold(big, thr, 255, cv2.THRESH_BINARY_INV)
                bw = cv2.copyMakeBorder(bw, 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=255)
                txt = pytesseract.image_to_string(bw, config="--psm 7")
                m = re.search(r"(\d+(?:\.\d+)?)\s*%", txt)
                if m and lo <= float(m.group(1)) <= hi:
                    v = float(m.group(1))
                    votes[v] = votes.get(v, 0) + 1
    if not votes:
        return None
    ranked = sorted(votes.items(), key=lambda kv: -kv[1])
    if ranked[0][1] >= 2 and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
        return ranked[0][0]
    return None


def ancient_read(img, cfg):
    """โหมด Ancient: อ่านค่า % ของทุกช่อง ให้ได้ครบและอยู่ในช่วงที่ยอมรับ
    ลำดับ: อ่านทั้งกรอบหลายเกณฑ์ -> ดึงเฉพาะเลขที่ตามด้วย % -> อ่านซ้ำเฉพาะแถวที่เพี้ยน
    คืน (ค่าแต่ละช่อง, ข้อความของแต่ละช่อง) หรือ None ถ้ายังอ่านไม่ได้"""
    total = cfg["total_slots"]
    lo, hi = float(cfg["row_min"]), float(cfg["row_max"])
    datas = []
    for thr in (140, "otsu", 170, 115):
        data = ocr_data(preprocess(img, thr))
        datas.append(data)
        entries = group_entries(data)
        vals = ancient_vals(entries, cfg)
        if vals is not None:
            return vals, entries
        pct = percent_tokens(data)
        if len(pct) == total and all(lo <= v <= hi for v in pct):
            return pct, [f"{fmt_num(v)}%" for v in pct]

    # แถวที่เพี้ยน (เช่น แถวบนสุดโดนเงา/ขอบกรอบรบกวน) อ่านซ้ำเฉพาะแถว
    for data in (datas[0], datas[1]):
        boxes = group_boxes(data)
        if len(boxes) > total:
            boxes = [b for b in boxes if len(b["text"]) >= 12]
        if len(boxes) != total:
            continue
        vals, texts = [], []
        for b in boxes:
            m = re.search(r"(\d+(?:\.\d+)?)\s*%", b["text"])
            v = float(m.group(1)) if m and lo <= float(m.group(1)) <= hi else None
            if v is None:
                v = row_reocr(img, b["top"], b["bottom"], lo, hi)
            if v is None:
                break
            vals.append(v)
            texts.append(b["text"] if m else f"{fmt_num(v)}% (อ่านซ้ำเฉพาะแถว)")
        if len(vals) == total:
            return vals, texts
    return None


# ---------------------------------------------------------------- เช็กเงื่อนไข
def parse_values(text):
    """ดึงตัวเลขที่ตามหลังเครื่องหมาย + (ถ้าไม่มี + ใช้ตัวเลขทุกตัว) รองรับทศนิยม เช่น +0.23%"""
    pat_plus = r"\+\s*(\d[\d,]*(?:\.\d+)?)"
    pat_any = r"\d[\d,]*(?:\.\d+)?"
    nums = re.findall(pat_plus, text) or re.findall(pat_any, text)
    return [float(n.replace(",", "")) for n in nums]


def value_ok(text, cmp_op, target, upper=""):
    """เช็กค่าตัวเลขของบรรทัด
    cmp_op "="  : ตรงเป๊ะกับ target
    cmp_op ">=" : ตั้งแต่ target ขึ้นไป (ถ้าใส่ upper = ไม่เกิน upper ด้วย จึงเป็นช่วง target..upper)"""
    vals = parse_values(text)
    if not vals:
        return False
    got = vals[-1]
    target, upper = str(target).strip(), str(upper).strip()
    if cmp_op == ">=":
        lo = float(target) if target else None
        hi = float(upper) if upper else None

        def in_range(x):
            return (lo is None or x >= lo) and (hi is None or x <= hi)
        if in_range(got):
            return True
        if hi is not None and float(got).is_integer():       # OCR อ่านเครื่องหมาย + เป็นเลข 4 นำหน้า (เช่น +120 -> 4120)
            g = str(int(got))
            if len(g) >= 3 and g.startswith(EXTRA_PREFIX):
                return in_range(float(g[len(EXTRA_PREFIX):]))
        return False
    tv = float(target)
    cands = {tv}
    try:
        cands.add(float(EXTRA_PREFIX + target))   # + ถูกอ่านเป็น 4
    except ValueError:
        pass
    return any(abs(got - c) < 1e-9 for c in cands)


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fuzzy_contains(text, kw):
    """เจอชื่อ kw ในข้อความ (ไม่สนตัวพิมพ์/ช่องว่าง) หรือคล้ายมากพอกรณี OCR อ่านเพี้ยนเล็กน้อย"""
    nt, nk = _norm(text), _norm(kw)
    if not nk:
        return True
    if nk in nt:
        return True
    n = len(nk)
    for w in (n, n - 1, n + 1):
        if w < 3:
            continue
        for i in range(0, len(nt) - w + 1):
            if difflib.SequenceMatcher(None, nk, nt[i:i + w]).ratio() >= FUZZY_THRESHOLD:
                return True
    return False


def target_matches(text, tg):
    kws = [k.strip() for k in tg["keywords"].split("|") if k.strip()]
    if kws and not any(fuzzy_contains(text, k) for k in kws):
        return False
    v, mx = tg["value"].strip(), str(tg.get("max", "")).strip()
    if v or (mx and tg["cmp"] == ">="):
        return value_ok(text, tg["cmp"], v, mx if tg["cmp"] == ">=" else "")
    return True


def can_assign(lists, used=frozenset(), idx=0):
    """เป้าหมายแต่ละอย่างต้องได้ช่องที่ไม่ซ้ำกัน"""
    if idx == len(lists):
        return True
    return any(can_assign(lists, used | {s}, idx + 1) for s in lists[idx] if s not in used)


def parse_percent(text):
    """ดึงเลข % ของแถว เช่น 'Deals 14% additional damage ...' -> 14 (ไม่เจอ % ใช้ตัวเลขตัวแรก)"""
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", text) or re.search(r"(\d+(?:\.\d+)?)", text)
    return float(m.group(1)) if m else None


def ancient_vals(entries, cfg):
    """ค่าของแต่ละช่อง (list) ถ้าอ่านได้ครบและอยู่ในช่วงที่ยอมรับ ไม่งั้นคืน None (ถือว่า OCR อ่านเพี้ยน)"""
    total = cfg["total_slots"]
    if len(entries) != total:
        return None
    lo, hi = float(cfg["row_min"]), float(cfg["row_max"])
    vals = [parse_percent(e) for e in entries]
    if any(v is None or not (lo <= v <= hi) for v in vals):
        return None
    return vals


def weapon_valid_values(cfg):
    out = []
    for p in re.split(r"[,\s]+", str(cfg.get("valid_values", "")).strip()):
        try:
            if p:
                out.append(int(float(p)))
        except ValueError:
            pass
    if out:
        return out
    d = WEAPON_STATS.get(cfg.get("stat_name")) or WEAPON_STATS[WEAPON_STAT_ORDER[0]]
    return [int(float(x)) for x in d["valid"].split(",")]


def weapon_row_value(text, cfg):
    """ค่าของสเตตัสที่นับในแถวนี้
    0 = แถวนี้ไม่ใช่สเตตัสที่นับ / ตัวเลข = ค่าที่อ่านได้ / None = เป็นสเตตัสนี้แต่อ่านตัวเลขไม่ชัด (ให้อ่านซ้ำ)
    รองรับตัวเลขที่ถูกตัดขึ้นบรรทัดใหม่ เช่น 'ATK +1 50%' = 150"""
    name = (cfg.get("stat_name") or "").strip() or "Ancient Power Skill ATK"
    hit = fuzzy_contains(text, name)
    if not hit:    # ชื่ออ่านเพี้ยนหนัก: ถ้ายังเจอคำเด่น 2 คำแรกของชื่อ ก็ถือว่าเป็นสเตตัสนี้
        words = re.findall(r"[A-Za-z]{4,}", name)[:2]
        loose = WEAPON_STATS.get(name, {}).get("loose", True)     # loose=False ต้องเจอครบทุกคำ กันนับแถวสเตตัสอื่นที่ชื่อคล้าย
        hit = bool(words) and (any if loose else all)(fuzzy_contains(text, w) for w in words)
    if not hit:
        return 0
    m = re.search(r"ATK\D{0,3}((?:\d[\s,]*)+)", text, re.IGNORECASE) or re.search(r"\+\s*((?:\d[\s,]*)+)", text)
    if not m:
        return None
    digits = re.sub(r"\D", "", m.group(1))
    valid = weapon_valid_values(cfg)
    cands = [digits] + ([digits[1:]] if digits.startswith(EXTRA_PREFIX) else [])    # เครื่องหมาย + ถูกอ่านเป็น 4
    for c in cands:
        if c and int(c) in valid:
            return int(c)
    return None


def weapon_vals(entries, cfg):
    """ค่าของแต่ละแถว (list) ถ้าอ่านได้ครบและชัดเจน ไม่งั้นคืน None"""
    if len(entries) != cfg["total_slots"]:
        return None
    vals = [weapon_row_value(e, cfg) if str(e).strip() else None for e in entries]    # แถวว่าง = อ่านไม่ได้ ไม่ใช่ 0
    return None if any(v is None for v in vals) else vals


def weapon_read(img, cfg):
    """อ่านทั้งกรอบหลายเกณฑ์จนได้ค่าครบทุกแถว คืน (ค่าแต่ละแถว, ข้อความแต่ละแถว) หรือ None"""
    total = cfg["total_slots"]
    rows = read_rows(img, total)
    if rows is not None:
        vals = weapon_vals(rows, cfg)
        if vals is not None:
            return vals, rows
    for thr in (140, "otsu", 170, 115):
        entries = group_entries(ocr_data(preprocess(img, thr)))
        if len(entries) > total:                       # ตัดเศษข้อความสั้นๆ (เช่น ไอคอนลูกศร) ที่หลุดมา
            entries = [e for e in entries if len(e) >= 8]
        vals = weapon_vals(entries, cfg)
        if vals is not None:
            return vals, entries
    return None


def fmt_num(v):
    return str(int(v)) if float(v).is_integer() else f"{v:g}"


def jade_active(t):
    """แถวของ Jade Luna ที่ต้องเช็กจริง: ติ๊กเปิด และใส่คำหรือค่าตัวเลขอย่างน้อย 1 อย่าง (เว้นว่างทั้งคู่ = ไม่เช็กแถวนั้น)"""
    has_max = t.get("cmp") == ">=" and bool(str(t.get("max", "")).strip())
    return bool(t["on"] and (t["keywords"].strip() or t["value"].strip() or has_max))


def clothing_sum(entries, cfg):
    """ผลรวมค่าตัวเลขของบรรทัดในช่องที่ค้นหา (ถ้าใส่ sum_kw = นับเฉพาะบรรทัดที่มีคำนั้น) คืน (ผลรวม, [ค่าที่นับ])"""
    kws = [k.strip() for k in str(cfg.get("sum_kw", "")).split("|") if k.strip()]
    vals = []
    for sl in cfg["slots"]:
        if sl - 1 >= len(entries):
            continue
        text = entries[sl - 1]
        if kws and not any(fuzzy_contains(text, k) for k in kws):
            continue
        nums = parse_values(text)
        if nums:
            vals.append(nums[-1])
    return sum(vals), vals


def evaluate(entries, cfg):
    """คืน (ผ่านไหม, {ลำดับเป้าหมาย: [ช่องที่ตรง]})  ตามโหมดของโปรไฟล์"""
    if cfg["profile"] == "ancient":
        vals = ancient_vals(entries, cfg)
        if vals is None:
            return False, {}
        s, tgt = sum(vals), float(cfg["target_sum"])
        done = s >= tgt if cfg["cmp"] == ">=" else abs(s - tgt) < 1e-9
        me = str(cfg.get("min_each", "")).strip()
        if me and not all(v >= float(me) for v in vals):
            done = False
        return done, {"vals": vals, "sum": s}
    if cfg["profile"] == "weapon":
        vals = weapon_vals(entries, cfg)
        if vals is None:
            return False, {}
        s_, tgt = sum(vals), float(cfg["target_sum"])
        return (s_ >= tgt if cfg["cmp"] == ">=" else abs(s_ - tgt) < 1e-9), {"vals": vals, "sum": s_}
    if cfg["profile"] in JADE_LIKE:
        # แต่ละแถวที่เปิดไว้ผูกกับช่องเดียวกัน (แถว i = ช่อง i) ต้องตรงครบทุกแถว
        matches, ok_all, any_on = {}, True, False
        for i, tg in enumerate(cfg["targets"]):
            if not jade_active(tg):
                continue
            any_on = True
            ok = i < len(entries) and target_matches(entries[i], tg)
            matches[i] = [i + 1] if ok else []
            ok_all = ok_all and ok
        return (ok_all and any_on), matches

    # rune: เป้าหมายไปออกช่องไหนในช่องที่ค้นหาก็ได้
    slots = cfg["slots"]
    targets = [t for t in cfg["targets"] if (jade_active(t) if cfg["profile"] == "clothing" else t["on"])]
    matches = {}
    for ti, tg in enumerate(targets):
        matches[ti] = [s for s in slots if s - 1 < len(entries) and target_matches(entries[s - 1], tg)]
    lists = list(matches.values())
    done = None                                   # None = ไม่มีเงื่อนไขรายเป้าหมายให้เช็ก
    if lists:
        if cfg["goal"] == "any":
            done = any(lists)
        elif cfg["goal"] == "two":
            # ต้องเจออย่างน้อย 2 เป้าหมาย โดยแต่ละเป้าหมายอยู่คนละบรรทัด (ไม่สนว่าเป็นบรรทัดไหน)
            done = any(all(c) and can_assign(list(c)) for c in itertools.combinations(lists, 2))
        else:
            done = all(lists) and can_assign(lists)
    if cfg["profile"] == "clothing" and cfg.get("sum_on"):
        # ผลรวมแยกจาก 'หยุดเมื่อ' ทำงานพร้อมกันได้ (ผ่านอย่างใดอย่างหนึ่ง / ต้องผ่านทั้งคู่) หรือเปิดผลรวมอย่างเดียวก็ได้
        total, vals = clothing_sum(entries, cfg)
        tgt = float(cfg["sum_target"])
        done_s = total >= tgt if cfg.get("sum_cmp", ">=") == ">=" else abs(total - tgt) < 1e-9
        matches["sum"], matches["vals"] = total, vals
        if done is None:
            return done_s, matches
        return ((done and done_s) if cfg.get("combine") == "all" else (done or done_s)), matches
    return bool(done), matches


# ---------------------------------------------------------------- อธิบายผลตอนสุ่มได้ค่าที่ต้องการ (ข้อมูลสำหรับ popup)
def describe_target(t):
    """สรุปเงื่อนไขของเป้าหมาย 1 แถวเป็นข้อความสั้นๆ เช่น “Magic Def” · ค่า = 80"""
    kws = [k.strip() for k in str(t.get("keywords", "")).split("|") if k.strip()]
    kw = " หรือ ".join(kws) if kws else "อะไรก็ได้"
    v, mx = str(t.get("value", "")).strip(), str(t.get("max", "")).strip()
    if t.get("cmp") == ">=" and (v or mx):
        tail = f" · ค่า {v or '…'}–{mx}" if mx else f" · ค่า ≥ {v}"
    elif v:
        tail = f" · ค่า = {v}"
    else:
        tail = ""
    return f"“{kw}”{tail}"


def discord_target_text(run):
    """สรุปเป้าหมายของโหมดปัจจุบันเป็นข้อความสั้นๆ สำหรับสถานะ Discord"""
    try:
        key = run.get("profile")
        first = lambda t: ([k.strip() for k in str(t.get("keywords", "")).split("|") if k.strip()] or ["อะไรก็ได้"])[0]
        if key == "ancient":
            return f"ผลรวม % {run.get('cmp', '>=')} {run.get('target_sum', '')}".strip()
        if key == "weapon":
            return f"{run.get('stat_name', '')} ผลรวม {run.get('cmp', '>=')} {run.get('target_sum', '')}".strip()
        if key in JADE_LIKE:
            return ", ".join(f"ช่อง {s} {first(run['targets'][s - 1])}" for s in run.get("slots", []))
        act = [t for t in run.get("targets", []) if (jade_active(t) if key == "clothing" else t.get("on"))]
        parts = [first(t) for t in act]
        if key == "clothing" and run.get("sum_on"):
            parts.append(f"ผลรวม {run.get('sum_cmp', '>=')} {run.get('sum_target', '')}")
        return ", ".join(parts)
    except Exception:
        return ""


def _goal_met(lists, goal):
    """เงื่อนไข 'หยุดเมื่อ' ของ Rune/Clothing ดูจากช่องที่ตรงของแต่ละเป้าหมาย (None = ไม่มีเป้าหมายรายแถวให้เช็ก)"""
    if not lists:
        return None
    if goal == "any":
        return any(lists)
    if goal == "two":
        return any(all(c) and can_assign(list(c)) for c in itertools.combinations(lists, 2))
    return all(lists) and can_assign(lists)


def explain_result(cfg, entries, matches, resets):
    """สร้างคำอธิบายผลตอนหยุดเพราะได้ค่าที่ต้องการ แยกตามโหมด
    คืน dict: key/icon/mode/resets, headline (สรุปสั้น), why (โหมดนี้ตัดสินอย่างไร),
    items = [{ok, title, want, got, raw}] (รายการที่ตรวจ), all = [ข้อความทุกช่องที่อ่านได้]"""
    key = cfg["profile"]
    cm = lambda x: "≥" if x == ">=" else "="
    reach = lambda x: "ถึงเป้า" if x == ">=" else "ตรงเป้าพอดี"
    info = {"key": key, "icon": PROFILES[key]["icon"], "mode": PROFILES[key]["name"], "resets": resets,
            "headline": "", "why": "", "items": [],
            "all": [f"ช่อง {i}: {str(t).strip() or '(อ่านไม่ได้)'}" for i, t in enumerate(entries, 1)]}
    items = info["items"]

    def add(ok, title, want="", got="", raw=""):
        items.append({"ok": bool(ok), "title": title, "want": want, "got": got, "raw": raw})

    def text_of(s):
        return str(entries[s - 1]).strip() if 0 < s <= len(entries) else ""

    def nums(vals):
        return " + ".join(fmt_num(v) for v in vals) if vals else "0"

    if key in JADE_LIKE:
        act = [(i, t) for i, t in enumerate(cfg["targets"]) if jade_active(t)]
        info["headline"] = f"ตรงครบทั้ง {len(act)} แถวที่เปิดไว้พร้อมกัน"
        info["why"] = ("Jade Luna ผูกแต่ละแถวเข้ากับช่องเดียวกันในเกม (แถว 1 = ช่อง 1, แถว 2 = ช่อง 2 …) "
                       "จึงหยุดเมื่อ 'ทุกแถวที่เปิดไว้' ตรงเงื่อนไขพร้อมกันในรอบเดียว")
        for i, t in act:
            add(matches.get(i), f"ช่อง {i + 1}", describe_target(t), text_of(i + 1))

    elif key == "rune":
        act = [t for t in cfg["targets"] if t["on"]]
        goal = cfg.get("goal", "all")
        sl = ", ".join(str(s) for s in cfg["slots"])
        if goal == "any":
            info["headline"] = "เจอสกิลที่ต้องการแล้ว"
            info["why"] = (f"Rune สุ่มช่อง {sl} สกิลจะออกช่องไหนก็ได้ ตั้งไว้ว่า 'เจอเป้าหมายใดอย่างหนึ่งก็พอ' "
                           "จึงหยุดทันทีที่เจอสกิลหนึ่งในรายการ")
        else:
            info["headline"] = f"เจอครบทั้ง {len(act)} สกิลที่ต้องการ"
            info["why"] = (f"Rune สุ่มช่อง {sl} สกิลจะออกช่องไหนก็ได้ ตั้งไว้ว่า 'ครบทุกเป้าหมาย' "
                           "จึงหยุดเมื่อทุกสกิลในรายการออกพร้อมกัน โดยแต่ละสกิลอยู่คนละช่อง")
        for ti, t in enumerate(act):
            hit = matches.get(ti) or []
            add(hit, f"เป้าหมายที่ {ti + 1}", describe_target(t),
                ", ".join(f"ช่อง {s}: {text_of(s)}" for s in hit) if hit else "ไม่พบในรอบนี้ (ไม่จำเป็นตามเงื่อนไขที่ตั้ง)")

    elif key == "ancient":
        vals, s = matches["vals"], matches["sum"]
        me = str(cfg.get("min_each", "")).strip()
        info["headline"] = f"ผลรวม % ของทั้ง {len(vals)} ช่อง = {fmt_num(s)} {reach(cfg['cmp'])} ({cm(cfg['cmp'])} {cfg['target_sum']})"
        info["why"] = "Ancient อ่านเลข % ของทุกช่องมารวมกัน แล้วหยุดเมื่อผลรวมถึงเป้าหมาย" + (
            f" (และแต่ละช่องต้องไม่ต่ำกว่า {me})" if me else "")
        for i, v in enumerate(vals, 1):
            add(True, f"ช่อง {i}", f"อย่างน้อย {me}" if me else "", f"{fmt_num(v)}%", text_of(i))
        add(True, "ผลรวม", f"{cm(cfg['cmp'])} {cfg['target_sum']}", f"{nums(vals)} = {fmt_num(s)}")

    elif key == "weapon":
        vals, s = matches["vals"], matches["sum"]
        stat = cfg.get("stat_name", "")
        info["headline"] = f"ผลรวม {stat} = {fmt_num(s)} {reach(cfg['cmp'])} ({cm(cfg['cmp'])} {cfg['target_sum']})"
        info["why"] = (f"Weapon นับเฉพาะแถวที่เป็น {stat} ออกแถวไหนก็ได้ (แถวที่เป็นสเตตัสอื่นนับเป็น 0) "
                       "แล้วหยุดเมื่อผลรวมถึงเป้าหมาย")
        for i, v in enumerate(vals, 1):
            add(v > 0, f"แถว {i}", "", f"นับ +{fmt_num(v)}" if v > 0 else "ไม่ใช่สเตตัสที่นับ (นับเป็น 0)", text_of(i))
        add(True, "ผลรวม", f"{cm(cfg['cmp'])} {cfg['target_sum']}", f"{nums(vals)} = {fmt_num(s)}")

    else:  # clothing
        act = [t for t in cfg["targets"] if jade_active(t)]
        lists = [matches.get(ti) or [] for ti in range(len(act))]
        goal, combine = cfg.get("goal", "any"), cfg.get("combine", "any")
        goal_ok = _goal_met(lists, goal)
        sum_ok = None
        if cfg.get("sum_on") and "sum" in matches:
            tgt = float(cfg["sum_target"])
            sum_ok = matches["sum"] >= tgt if cfg.get("sum_cmp", ">=") == ">=" else abs(matches["sum"] - tgt) < 1e-9
        goal_txt = {"any": "เจอเป้าหมายใดอย่างหนึ่ง", "two": "เจออย่างน้อย 2 เป้าหมาย (คนละบรรทัด)",
                    "all": "เจอครบทุกเป้าหมาย (คนละบรรทัด)"}.get(goal, "")
        sl = ", ".join(str(s) for s in cfg["slots"])
        if goal_ok is not None and sum_ok is not None:
            if combine == "all":
                info["headline"] = "ผ่านทั้งเงื่อนไขรายเป้าหมายและผลรวม"
                info["why"] = f"Clothing ตั้งไว้ว่า 'ต้องผ่านทั้ง 2 อย่างพร้อมกัน' คือ {goal_txt} และ ผลรวมถึงเป้า (ค้นช่อง {sl})"
            else:
                passed = [n for n, ok in (("เงื่อนไขรายเป้าหมาย", goal_ok), ("ผลรวม", sum_ok)) if ok]
                info["headline"] = "ผ่าน" + " และ ".join(passed)
                info["why"] = (f"Clothing ตั้งไว้ว่า 'ผ่านอย่างใดอย่างหนึ่งก็หยุด' ระหว่าง {goal_txt} กับ ผลรวมถึงเป้า "
                               f"(ค้นช่อง {sl}) รอบนี้ผ่านด้วย{' และ '.join(passed)}")
        elif sum_ok is not None:
            info["headline"] = f"ผลรวมของค่าทุกช่องที่ค้น = {fmt_num(matches['sum'])} {reach(cfg.get('sum_cmp', '>='))}"
            info["why"] = f"Clothing เปิดเฉพาะ 'ผลรวม' จึงหยุดเมื่อค่าที่นับได้จากช่อง {sl} รวมกันถึงเป้าหมาย"
        else:
            info["headline"] = goal_txt
            info["why"] = f"Clothing ค้นหาในช่อง {sl} เป้าหมายจะออกบรรทัดไหนก็ได้ จึงหยุดเมื่อ{goal_txt}"
        for ti, t in enumerate(act):
            hit = lists[ti]
            add(hit, f"เป้าหมายที่ {ti + 1}", describe_target(t),
                ", ".join(f"ช่อง {s}: {text_of(s)}" for s in hit) if hit else "ไม่พบในรอบนี้ (ไม่จำเป็นตามเงื่อนไขที่ตั้ง)")
        if sum_ok is not None:
            kw = str(cfg.get("sum_kw", "")).strip()
            add(sum_ok, "ผลรวม", f"{cm(cfg.get('sum_cmp', '>='))} {cfg['sum_target']}" + (f" (นับเฉพาะ “{kw}”)" if kw else ""),
                f"{nums(matches.get('vals'))} = {fmt_num(matches['sum'])}" + ("" if sum_ok else " (ยังไม่ถึง แต่ผ่านด้วยเงื่อนไขอื่นแล้ว)"))
    return info


# ---------------------------------------------------------------- วินิจฉัยปัญหา: บอกว่าพลาดขั้นตอนไหน / เพราะอะไร / แก้ตรงไหน
# (ข้อมูลสำหรับ popup แจ้งปัญหา แต่ละรายการ = dict จาก make_problem)
SPEED_LABELS = {"click_hold": "กดค้างปุ่ม", "settle": "รอให้ภาพนิ่ง", "min_wait": "รออย่างน้อย",
                "max_wait": "รอนานสุด", "max_resets": "Reset สูงสุด"}
DEBUG_HINT = ("กด 'ทดสอบอ่านค่า' ในแท็บ ① เพื่อดูภาพที่โปรแกรมเห็น (บันทึกเป็นไฟล์ debug_capture.png ในโฟลเดอร์ BeeHappy ใต้ %LOCALAPPDATA%) "
              "แล้วเทียบกับหน้าจอเกม")


def make_problem(title, why, fix, tab=None, sev="error", detail=""):
    """ปัญหา 1 รายการ: tab = แท็บที่ต้องไปแก้ (setup/goal/pace หรือ None) · sev = error (ต้องแก้ก่อนถึงจะรันได้) / warn (ควรตรวจ)"""
    return {"title": title, "why": why, "fix": [x for x in fix if x], "tab": tab, "sev": sev, "detail": str(detail or "")}


def step_label(tab):
    try:
        return " ".join(dict(TABS)[tab].split())
    except Exception:
        return "ระหว่างสุ่ม"


def problems_text(problems, context=""):
    """ข้อความธรรมดาของรายการปัญหา (ใช้ตอนกด 'คัดลอก' หรือถ้าสร้างหน้าต่างไม่ได้)"""
    lines = [f"{APP_NAME} v{APP_VERSION}" + (f" · {context}" if context else "")]
    for i, p in enumerate(problems, 1):
        lines += ["", f"[{i}] ({'ต้องแก้' if p['sev'] == 'error' else 'ควรตรวจ'}) {p['title']}",
                  f"ขั้นตอน: {step_label(p['tab'])}", f"เกิดจาก: {p['why']}", "วิธีแก้:"]
        lines += [f"  {k}. {s}" for k, s in enumerate(p["fix"], 1)]
        if p["detail"]:
            lines += ["รายละเอียด:", p["detail"]]
    return "\n".join(lines)


def check_speed(com):
    """ตรวจแท็บ ③ ว่าค่าที่ตั้งใช้งานได้จริงไหม (com ต้องมี click_hold/settle/min_wait/max_wait/max_resets เป็นตัวเลข)"""
    out = []
    if com["max_resets"] < 1:
        out.append(make_problem(
            "'Reset สูงสุด' ต้องมากกว่า 0",
            f"ตั้งไว้ {com['max_resets']} โปรแกรมจึงไม่ได้ Reset เลยสักครั้ง แล้วรายงานว่า 'ครบจำนวนครั้ง' ทันที",
            ["แท็บ ③ → ช่อง 'Reset สูงสุด' ใส่จำนวนครั้งที่ยอมให้สุ่ม เช่น 3000"], tab="pace"))
    bad = [SPEED_LABELS[k] for k in ("click_hold", "settle", "min_wait") if com[k] < 0]
    if com["max_wait"] <= 0:
        bad.append(SPEED_LABELS["max_wait"])
    if bad:
        out.append(make_problem(
            "ค่าเวลาในแท็บ ③ ใช้ไม่ได้",
            "ช่อง " + ", ".join(bad) + " ติดลบหรือเป็น 0 โปรแกรมจะทำงานผิดพลาด หรืออ่านผลก่อนที่เกมจะแสดงผลใหม่",
            ["แท็บ ③ → ใส่ค่าเป็นวินาทีที่มากกว่า 0 หรือเลือกพรีเซ็ตตาม FPS ของเกม"], tab="pace"))
    elif com["min_wait"] > com["max_wait"] or com["settle"] > com["max_wait"]:
        out.append(make_problem(
            "เวลารอสูงสุดน้อยกว่าเวลารอขั้นต่ำ/เวลารอให้ภาพนิ่ง",
            f"รอนานสุด {com['max_wait']:g}s แต่ รออย่างน้อย {com['min_wait']:g}s / รอให้ภาพนิ่ง {com['settle']:g}s "
            "ภาพจึงไม่มีทางถือว่า 'นิ่ง' ทัน โปรแกรมจะรอจนครบ 'รอนานสุด' ทุกรอบ ทำให้ช้ากว่าที่ควร",
            ["แท็บ ③ → ทำให้ 'รอนานสุด' มากกว่าทั้ง 'รออย่างน้อย' และ 'รอให้ภาพนิ่ง'"], tab="pace", sev="warn"))
    elif com["max_wait"] < 0.5:
        out.append(make_problem(
            "'รอนานสุด' สั้นมาก",
            f"รอผลไม่เกิน {com['max_wait']:g} วินาทีหลังคลิก ถ้าเกมแสดงผลช้ากว่านั้น โปรแกรมจะอ่านภาพเก่าแล้วสุ่มผิดจังหวะ",
            ["แท็บ ③ → เพิ่ม 'รอนานสุด' หรือเลือกพรีเซ็ตตาม FPS ของเกม"], tab="pace", sev="warn"))
    return out


def check_goal(cfg):
    """ตรวจแท็บ ② ว่าเป้าหมายที่ตั้งไว้ใช้งานได้จริงและเป็นไปได้ไหม (cfg = ค่าที่เตรียมรันแล้ว)"""
    key, out = cfg["profile"], []

    def add(title, why, fix, sev="error"):
        out.append(make_problem(title, why, fix, tab="goal", sev=sev))

    nothing = ("ยังไม่ได้ตั้งเป้าหมาย", "ไม่มีแถวไหนที่ตั้งไว้ครบ โปรแกรมจึงไม่รู้ว่าต้องหยุดเมื่อเจออะไร")
    if key in ("jade", "lunahat", "rune", "clothing"):
        tgs, slots = cfg["targets"], cfg.get("slots") or []
        if key == "rune":
            act = [t for t in tgs if t["on"]]
            blank = [i for i, t in enumerate(tgs, 1)
                     if t["on"] and not (t["keywords"].strip() or t["value"].strip() or str(t.get("max", "")).strip())]
            if not act:
                add(nothing[0], nothing[1], ["แท็บ ② → เปิดสวิตช์ของแถวที่ต้องการ แล้วเลือกสกิลที่อยากได้"])
            if blank:
                add("เปิดสวิตช์ไว้แต่ยังไม่ได้เลือกสกิล (แถว " + ", ".join(map(str, blank)) + ")",
                    "แถวที่เปิดไว้แต่ว่างเปล่าจะ 'ตรงกับทุกอย่าง' โปรแกรมจึงหยุดตั้งแต่ Reset ครั้งแรกและบอกว่าสำเร็จ ทั้งที่ยังไม่ใช่สกิลที่ต้องการ",
                    ["แท็บ ② → เลือกสกิลในแถวเหล่านั้น หรือปิดสวิตช์แถวที่ไม่ใช้"])
        else:
            act = [t for t in tgs if jade_active(t)]
            blank = [i for i, t in enumerate(tgs, 1) if t["on"] and not jade_active(t)]
            if not act and not (key == "clothing" and cfg.get("sum_on")):
                add(nothing[0], nothing[1] + " (ต้องติ๊กเปิดแถว และใส่คำหรือค่าตัวเลขอย่างน้อย 1 อย่าง)",
                    ["แท็บ ② → ติ๊กเปิดแถวที่ต้องการ แล้วใส่ชื่อสเตตัส/ค่าที่อยากได้"] +
                    (["หรือเปิด 'ผลรวม' อย่างเดียวก็ได้"] if key == "clothing" else []))
            if blank:
                add("แถว " + ", ".join(map(str, blank)) + " ติ๊กเปิดไว้ แต่ยังไม่ได้ใส่คำหรือค่า จึงไม่ถูกตรวจ",
                    "แถวที่เปิดอยู่แต่ช่องคำและช่องค่าว่างทั้งคู่ โปรแกรมจะข้ามแถวนั้น ทั้งที่คุณอาจคิดว่ากำลังตรวจอยู่",
                    ["แท็บ ② → ใส่คำหรือค่าในแถวเหล่านั้น หรือปิดสวิตช์แถวที่ไม่ใช้"], sev="warn")
        if key in JADE_LIKE:
            total = cfg["total_slots"]
            far = [i for i, t in enumerate(tgs, 1) if jade_active(t) and i > total]
            if far:
                add("เป้าหมายแถว " + ", ".join(map(str, far)) + " เกินจำนวนช่องที่ตั้งไว้",
                    f"Jade Luna ผูกแถว N กับช่อง N แต่ตั้ง 'จำนวนช่องทั้งหมดในกรอบ' ไว้ {total} ช่อง แถวเหล่านั้นจึงไม่มีทางตรง",
                    ["แท็บ ② → เพิ่ม 'จำนวนช่องทั้งหมดในกรอบ' ให้ตรงกับที่เกมแสดง หรือปิดแถวที่เกิน"])
        goal = cfg.get("goal", "any")
        if key in ("rune", "clothing") and act:
            if goal == "all" and len(act) > len(slots):
                add(f"ตั้งไว้ว่า 'ครบทุกเป้าหมาย' {len(act)} อย่าง แต่ค้นหาแค่ {len(slots)} ช่อง",
                    "แต่ละเป้าหมายต้องอยู่คนละช่อง จำนวนช่องที่ค้นหาจึงต้องไม่น้อยกว่าจำนวนเป้าหมาย ตอนนี้ไม่มีทางครบ",
                    ["แท็บ ② → เพิ่มเลขใน 'ช่องที่ค้นหา' ให้ครบ เช่น 1,2,3", "หรือลดจำนวนเป้าหมายที่เปิด / เปลี่ยน 'หยุดเมื่อ' เป็น 'เจอเป้าหมายใดอย่างหนึ่งก็พอ'"])
            if goal == "two" and len(act) < 2:
                add("โหมด '2 ใน 3' ต้องเปิดอย่างน้อย 2 เป้าหมาย", f"ตอนนี้เปิดอยู่ {len(act)} เป้าหมาย จึงไม่มีทางได้ 2 อย่าง",
                    ["แท็บ ② → เปิดเป้าหมายเพิ่ม หรือเปลี่ยน 'หยุดเมื่อ' เป็น 'เจอเป้าหมายใดอย่างหนึ่งก็พอ'"])
            elif goal == "two" and len(slots) < 2:
                add("โหมด '2 ใน 3' ต้องค้นหาอย่างน้อย 2 ช่อง", f"ตอนนี้ค้นหาแค่ {len(slots)} ช่อง ได้ 2 เป้าหมายคนละบรรทัดไม่ได้",
                    ["แท็บ ② → เพิ่มเลขใน 'ช่องที่ค้นหา' เช่น 1,2,3"])
        if key == "clothing" and cfg.get("sum_on") and cfg.get("sum_cmp", ">=") == ">=":
            try:
                if float(cfg["sum_target"]) <= 0 and (not act or cfg.get("combine") != "all"):
                    add("ผลรวมที่ต้องการเป็น 0 จึงผ่านทันที",
                        "ตั้ง 'ผลรวม ≥ 0' ซึ่งจริงเสมอ โปรแกรมจะหยุดตั้งแต่ Reset ครั้งแรกและบอกว่าสำเร็จ",
                        ["แท็บ ② → ใส่ผลรวมที่ต้องการให้มากกว่า 0 เช่น 200"])
            except ValueError:
                pass
    elif key == "ancient":
        n, ts = cfg["total_slots"], float(cfg["target_sum"])
        lo, hi = float(cfg["row_min"]), float(cfg["row_max"])
        me = str(cfg.get("min_each", "")).strip()
        if cfg["cmp"] == ">=" and ts <= 0:
            add("ผลรวม % ที่ต้องการเป็น 0 จึงผ่านทันที", "ตั้ง 'ผลรวม ≥ 0' ซึ่งจริงเสมอ โปรแกรมจะหยุดตั้งแต่ Reset ครั้งแรก",
                ["แท็บ ② → ใส่ผลรวม % ที่ต้องการ เช่น 50"])
        elif cfg["cmp"] == ">=" and ts > n * hi:
            add("ผลรวม % ที่ต้องการสูงเกินกว่าจะเป็นไปได้",
                f"ตั้งผลรวม ≥ {fmt_num(ts)} แต่ {n} ช่อง ช่องละไม่เกิน {fmt_num(hi)} (ตามช่วงค่าที่ยอมรับ) รวมกันได้สูงสุด {n}×{fmt_num(hi)} = {fmt_num(n * hi)}",
                ["แท็บ ② → ลดผลรวมที่ต้องการ", "หรือแก้ 'ช่วงค่าที่ยอมรับ' ให้ตรงกับค่าสูงสุดที่เกมให้ได้จริง"])
        elif cfg["cmp"] == "=" and not (n * lo - 1e-9 <= ts <= n * hi + 1e-9):
            add("ผลรวม % ที่ต้องการอยู่นอกช่วงที่เป็นไปได้",
                f"ตั้งผลรวม = {fmt_num(ts)} แต่ {n} ช่อง รวมกันได้ระหว่าง {fmt_num(n * lo)} ถึง {fmt_num(n * hi)} เท่านั้น (ตามช่วงค่าที่ยอมรับ {fmt_num(lo)}–{fmt_num(hi)})",
                ["แท็บ ② → แก้ผลรวมที่ต้องการให้อยู่ในช่วงนั้น หรือแก้ 'ช่วงค่าที่ยอมรับ'"])
        if me and float(me) > hi:
            add("'ขั้นต่ำต่อช่อง' สูงกว่าค่าสูงสุดที่ยอมรับ", f"ขั้นต่ำต่อช่อง {me} แต่ช่วงค่าที่ยอมรับสูงสุดแค่ {fmt_num(hi)} จึงไม่มีช่องไหนผ่านเลย",
                ["แท็บ ② → ลด 'ขั้นต่ำต่อช่อง' หรือเพิ่มค่าสูงสุดของ 'ช่วงค่าที่ยอมรับ'"])
        elif me and cfg["cmp"] == "=" and float(me) * n > ts + 1e-9:
            add("'ขั้นต่ำต่อช่อง' ทำให้ผลรวมที่ต้องการเป็นไปไม่ได้",
                f"ขั้นต่ำช่องละ {me} × {n} ช่อง = {fmt_num(float(me) * n)} ซึ่งมากกว่าผลรวมที่ตั้งเป้าไว้ ({fmt_num(ts)})",
                ["แท็บ ② → ลด 'ขั้นต่ำต่อช่อง' หรือเพิ่มผลรวมที่ต้องการ"])
    elif key == "weapon":
        n, ts = cfg["total_slots"], float(cfg["target_sum"])
        vv = set(weapon_valid_values(cfg)) | {0}
        sums = None
        if len(vv) <= 30:
            sums = {0}
            for _ in range(n):
                sums = {s + v for s in sums for v in vv}
                if len(sums) > 200000:
                    sums = None
                    break
        if cfg["cmp"] == ">=" and ts <= 0:
            add("ผลรวมที่ต้องการเป็น 0 จึงผ่านทันที", "ตั้ง 'ผลรวม ≥ 0' ซึ่งจริงเสมอ โปรแกรมจะหยุดตั้งแต่ Reset ครั้งแรก",
                ["แท็บ ② → ใส่ผลรวมที่ต้องการให้มากกว่า 0"])
        elif sums:
            if cfg["cmp"] == ">=" and ts > max(sums):
                add("ผลรวมที่ต้องการสูงเกินกว่าจะเป็นไปได้",
                    f"ค่าที่เป็นไปได้ต่อแถวคือ {', '.join(str(v) for v in sorted(vv) if v)} ต่อให้ได้ค่าสูงสุดทุกแถว {n} แถว ก็รวมได้แค่ {max(sums)} แต่ตั้งเป้า ≥ {fmt_num(ts)}",
                    ["แท็บ ② → ลดผลรวมที่ต้องการ", "หรือเช็กช่อง 'ค่าที่เป็นไปได้ต่อแถว' ว่าครบตามที่เกมให้จริง"])
            elif cfg["cmp"] == "=" and (abs(ts - round(ts)) > 1e-9 or int(round(ts)) not in sums):
                add("ผลรวมที่ต้องการเป็นไปไม่ได้ตามค่าที่ตั้งไว้",
                    f"ค่าที่เป็นไปได้ต่อแถวคือ {', '.join(str(v) for v in sorted(vv) if v)} ผลรวม {n} แถวที่ทำได้เช่น "
                    + ", ".join(str(s) for s in sorted(sums)[:12]) + f" ... แต่ตั้งเป้า = {fmt_num(ts)} ซึ่งไม่อยู่ในนั้น",
                    ["แท็บ ② → เปลี่ยนเป็น 'ขึ้นไป (≥)' หรือแก้ผลรวมให้เป็นค่าที่เป็นไปได้", "หรือเช็กช่อง 'ค่าที่เป็นไปได้ต่อแถว'"])
    return out


def check_geometry(run, screen=None, client=None):
    """ตรวจพิกัดปุ่ม/กรอบ: ยังอยู่ในจอ (โหมดหน้าจอจริง) หรือในหน้าต่างเกม (โหมดหลังวินโดว์ ส่ง client=(กว้าง, สูง)) ไหม
    ในโหมดหลังวินโดว์ run ต้องเป็นพิกัดเทียบกับหน้าต่างเกมแล้ว  (Luna Hat: ตรวจกรอบซ้าย + จุดเลือกฝั่ง + ปุ่ม Select ด้วย)"""
    out = []
    regs = [("กรอบอ่านค่า", run["region"])]
    if run.get("region_l"):
        regs.append(("กรอบอ่านค่าฝั่งซ้าย", run["region_l"]))
    pts = [("ปุ่ม Reset", run["btn"])] + ([("ปุ่มยืนยัน", run["confirm"])] if run.get("confirm") else [])
    for nm, k_ in (("จุดเลือกฝั่งซ้าย", "pick_l"), ("จุดเลือกฝั่งขวา", "pick_r"), ("ปุ่ม Select", "select")):
        if run.get(k_):
            pts.append((nm, run[k_]))
    for rn, reg in regs:
        if reg["width"] < 30 or reg["height"] < 12:
            out.append(make_problem(
                f"{rn}เล็กเกินไป",
                f"กรอบกว้างแค่ {reg['width']}×{reg['height']} พิกเซล เล็กเกินกว่าจะมีตัวอักษรครบ จึงอ่านไม่ออก",
                [f"แท็บ ① → การ์ด '{rn}' กด 'ตั้งกรอบ (2 จุด)' ใหม่ ชี้มุมซ้ายบนแล้วมุมขวาล่าง ให้ครอบทุกแถวสเตตัสในเกม"], tab="setup"))
    if run["mode"] == "screen":
        for name, p in pts:
            if p[0] <= 1 and p[1] <= 1:
                out.append(make_problem(
                    f"ตำแหน่ง {name} อยู่ชิดมุมซ้ายบนสุดของจอ",
                    "มุมซ้ายบนสุดคือปุ่มหยุดฉุกเฉินของระบบ (FailSafe) พอเมาส์ไปอยู่ตรงนั้นโปรแกรมจะถูกสั่งหยุดทันที",
                    [f"แท็บ ① → กด 'ชี้ตำแหน่ง' ของ {name} ใหม่ ให้ตรงปุ่มจริงในเกม"], tab="setup"))
        if screen:
            L, T, W, H = screen
            for name, p in pts:
                if not (L <= p[0] < L + W and T <= p[1] < T + H):
                    out.append(make_problem(
                        f"ตำแหน่ง {name} อยู่นอกหน้าจอ",
                        f"ตั้งไว้ที่ ({p[0]}, {p[1]}) แต่หน้าจอตอนนี้กว้าง {W}×{H} มักเกิดจากเปลี่ยนความละเอียดจอ ถอดจอเสริม หรือย้ายเกมไปอีกจอหลังตั้งค่าไว้",
                        [f"แท็บ ① → กด 'ชี้ตำแหน่ง' ของ {name} ใหม่ ตอนที่เกมอยู่ตำแหน่งปัจจุบัน"], tab="setup"))
            for rn, reg in regs:
                if reg["left"] < L or reg["top"] < T or reg["left"] + reg["width"] > L + W or reg["top"] + reg["height"] > T + H:
                    out.append(make_problem(
                        f"{rn}อยู่นอกหน้าจอ (หรือตกขอบจอ)",
                        f"กรอบอยู่ที่ ({reg['left']}, {reg['top']}) ขนาด {reg['width']}×{reg['height']} แต่หน้าจอตอนนี้กว้าง {W}×{H} มักเกิดจากเปลี่ยนความละเอียดจอหรือย้ายเกมไปอีกจอ",
                        [f"แท็บ ① → กด 'ตั้งกรอบ (2 จุด)' ของ{rn} ใหม่ ตอนที่เกมอยู่ตำแหน่งปัจจุบัน"], tab="setup"))
    elif client:
        W, H = client
        for name, p in pts:
            if not (0 <= p[0] < W and 0 <= p[1] < H):
                out.append(make_problem(
                    f"ตำแหน่ง {name} อยู่นอกหน้าต่างเกม",
                    f"ตำแหน่ง ({p[0]}, {p[1]}) แต่หน้าต่างเกมตอนนี้กว้าง {W}×{H} มักเกิดจากย่อ/ขยายหน้าต่างเกมหรือเปลี่ยนความละเอียดหลังตั้งค่า",
                    ["แท็บ ① → กด 'เลือกหน้าต่างเกม' ใหม่ แล้วชี้ตำแหน่งปุ่ม/กรอบใหม่ โดยไม่เปลี่ยนขนาดหน้าต่างอีก"], tab="setup"))
        for rn, reg in regs:
            if reg["left"] < 0 or reg["top"] < 0 or reg["left"] + reg["width"] > W or reg["top"] + reg["height"] > H:
                out.append(make_problem(
                    f"{rn}อยู่นอกหน้าต่างเกม",
                    f"กรอบอยู่ที่ ({reg['left']}, {reg['top']}) ขนาด {reg['width']}×{reg['height']} แต่หน้าต่างเกมตอนนี้กว้าง {W}×{H}",
                    ["แท็บ ① → กด 'เลือกหน้าต่างเกม' ใหม่ แล้วกด 'ตั้งกรอบ (2 จุด)' ใหม่ โดยไม่เปลี่ยนขนาดหน้าต่างอีก"], tab="setup"))
    return out


def diagnose_image(img, mode):
    """เช็กภาพจากกรอบอ่านค่าว่าผิดปกติไหม (ดำสนิท / สีเดียวทั้งภาพ) คืน list ปัญหา (ว่าง = ปกติ)"""
    if img is None or not getattr(img, "size", 0):
        return [make_problem("จับภาพจากกรอบอ่านค่าไม่ได้", "ภาพที่ได้ว่างเปล่า (ขนาด 0) กรอบอาจตกขอบจอหรือหน้าต่างเกมเล็กลง",
                             ["แท็บ ① → ตั้งกรอบอ่านค่าใหม่", DEBUG_HINT], tab="setup")]
    mean, std = float(img.mean()), float(img.std())
    if mean < 2:
        if mode == "window":
            return [make_problem(
                "ภาพที่จับได้เป็นสีดำสนิท (โหมดหลังวินโดว์)",
                "เกมนี้ไม่ยอมให้จับภาพตอนอยู่หลังหน้าต่างอื่น (หรือหน้าต่างเกมถูกย่อ) โหมดนี้จึงเห็นแต่สีดำ อ่านตัวอักษรไม่ได้",
                ["แท็บ ① → เปลี่ยน 'โหมดการทำงาน' เป็น 'หน้าจอจริง' แล้วตั้งปุ่ม/กรอบใหม่", "ถ้าจะใช้โหมดหลังวินโดว์ต่อ: ห้ามย่อหน้าต่างเกม", DEBUG_HINT], tab="setup")]
        return [make_problem(
            "ภาพที่จับได้เป็นสีดำสนิท",
            "กรอบอ่านค่าไปอยู่บนพื้นที่ดำ: เกมอาจเปิดแบบ Fullscreen เต็มจอจริง (โปรแกรมจับภาพไม่ได้), อยู่คนละจอ, หรือกรอบไม่ได้ครอบเกม",
            ["ตั้งเกมเป็นโหมด Windowed หรือ Borderless แล้วตั้งกรอบอ่านค่าใหม่ (แท็บ ① → 'ตั้งกรอบ (2 จุด)')", DEBUG_HINT], tab="setup")]
    if std < 2.5:
        return [make_problem(
            "กรอบอ่านค่าไม่มีตัวอักษร (ภาพเป็นสีเดียวทั้งกรอบ)",
            "กรอบไปอยู่บนพื้นที่ว่าง ไม่ได้ครอบข้อความสเตตัส/สกิลในเกม จึงไม่มีอะไรให้อ่าน (เกมอาจขยับ หรือมีหน้าต่างอื่นบังอยู่)",
            ["เช็กว่าหน้าต่างผลสุ่มของเกมเปิดอยู่และไม่มีอะไรบัง", "แท็บ ① → 'ตั้งกรอบ (2 จุด)' ใหม่ ให้ครอบทุกแถวข้อความ", DEBUG_HINT], tab="setup")]
    return []


def diagnose_capture(img, cfg, entries):
    """วิเคราะห์ว่าทำไมอ่านค่าไม่ได้/ไม่ครบ จากภาพ + ข้อความที่ OCR อ่านมา คืน list ปัญหา (ว่าง = ไม่พบสิ่งผิดปกติ)"""
    out = diagnose_image(img, cfg["mode"])
    if out:
        return out
    key, total = cfg["profile"], cfg["total_slots"]
    texts = [str(e).strip() for e in entries]
    raw = "\n".join(f"ช่อง {i}: {t or '(อ่านไม่ได้)'}" for i, t in enumerate(texts, 1)) or "(ไม่มีข้อความที่อ่านได้)"
    got = sum(1 for t in texts if t)
    if not got:
        out.append(make_problem(
            "OCR อ่านข้อความจากกรอบไม่ได้เลย",
            "ภาพมีเนื้อหา แต่อ่านเป็นตัวอักษรไม่ได้: กรอบอาจครอบผิดที่ ตัวอักษรเล็ก/เบลอเกินไป หรือหน้าต่างเกมถูกย่อ/ขยายจากตอนตั้งค่า",
            ["แท็บ ① → 'ตั้งกรอบ (2 จุด)' ใหม่ ให้ครอบเฉพาะบรรทัดข้อความ ไม่เล็กหรือกว้างเกินไป", "ใช้ความละเอียดและ UI scale ของเกมเท่าตอนตั้งค่า", DEBUG_HINT], tab="setup"))
        return out
    if len(texts) > total:
        out.append(make_problem(
            f"อ่านได้ {len(texts)} บรรทัด มากกว่าที่ตั้งไว้ ({total} ช่อง)",
            "กรอบกว้าง/สูงเกินไปจนติดข้อความอื่นเข้ามา หรือ 'จำนวนช่องทั้งหมดในกรอบ' ตั้งน้อยกว่าที่เกมแสดงจริง",
            ["แท็บ ① → ตั้งกรอบใหม่ ให้ครอบตั้งแต่ช่องแรกถึงช่องสุดท้ายเท่านั้น", f"หรือแท็บ ② → แก้ 'จำนวนช่องทั้งหมดในกรอบ' ให้เป็น {len(texts)} ถ้าเกมแสดงจริงตามนั้น", DEBUG_HINT],
            tab="setup", detail=raw))
        return out
    if len(texts) < total:
        out.append(make_problem(
            f"อ่านได้ {len(texts)} จาก {total} ช่อง",
            "กรอบตัดข้อความบางช่องออก ตัวอักษรเล็กเกินไป หรือ 'จำนวนช่องทั้งหมดในกรอบ' ตั้งมากกว่าที่เกมแสดงจริง",
            ["แท็บ ① → ตั้งกรอบใหม่ ให้ครอบทุกช่องครบ", f"หรือแท็บ ② → แก้ 'จำนวนช่องทั้งหมดในกรอบ' ให้ตรงกับที่เกมแสดง (ตอนนี้ {total})", DEBUG_HINT],
            tab="setup", detail=raw))
        return out
    need = list(range(1, total + 1)) if key in SUM_PROFILES else [s for s in cfg.get("slots", []) if s <= total]
    blank = [s for s in need if not texts[s - 1]]
    if blank:
        out.append(make_problem(
            "บางช่องอ่านไม่ออก: ช่อง " + ", ".join(map(str, blank)),
            "กรอบครอบถึงช่องเหล่านั้น แต่ตัวอักษรอ่านไม่ได้ อาจเพราะกรอบเลื่อนไม่ตรง ตัวอักษรชนขอบ หรือเกมกำลังเล่นแอนิเมชันอยู่",
            ["แท็บ ① → ตั้งกรอบใหม่ ให้มีขอบเผื่อรอบข้อความเล็กน้อย", "แท็บ ③ → เพิ่ม 'รอให้ภาพนิ่ง' ถ้าเกมมีแอนิเมชันตอนสุ่มเสร็จ", DEBUG_HINT],
            tab="setup", detail=raw))
        return out
    if key == "ancient":
        try:
            lo, hi = float(cfg["row_min"]), float(cfg["row_max"])
            bad = []
            for i, t in enumerate(texts, 1):
                v = parse_percent(t)
                if v is None:
                    bad.append(f"ช่อง {i}: ไม่พบตัวเลข % ใน “{t}”")
                elif not lo <= v <= hi:
                    bad.append(f"ช่อง {i}: อ่านได้ {fmt_num(v)} ซึ่งอยู่นอกช่วง {fmt_num(lo)}–{fmt_num(hi)} (“{t}”)")
            if bad:
                out.append(make_problem(
                    "อ่านเลข % ไม่ได้ หรืออยู่นอกช่วงที่ยอมรับ",
                    "โปรแกรมถือว่านี่คืออ่านเพี้ยน จึงไม่ยอมนำค่ามารวม: ช่วงค่าที่ตั้งไว้อาจไม่ตรงกับเกม หรือ OCR อ่านตัวเลขผิด",
                    ["แท็บ ② → เช็ก 'ช่วงค่าที่ยอมรับ' ให้ครอบคลุมค่าที่เกมให้ได้จริง", "แท็บ ① → ตั้งกรอบใหม่ให้ตัวเลขชัดขึ้น", DEBUG_HINT],
                    tab="goal", detail="\n".join(bad)))
        except (KeyError, ValueError):
            pass
    elif key == "weapon":
        try:
            bad = []
            for i, t in enumerate(texts, 1):
                if weapon_row_value(t, cfg) is None:
                    bad.append(f"แถว {i}: เป็นสเตตัสที่นับ แต่อ่านตัวเลขไม่ชัดหรือไม่ตรงค่าที่เป็นไปได้ (“{t}”)")
            if bad:
                out.append(make_problem(
                    "อ่านตัวเลขของสเตตัสที่นับไม่ได้",
                    f"เจอชื่อสเตตัส {cfg.get('stat_name', '')} แล้ว แต่ตัวเลขที่อ่านได้ไม่อยู่ในรายการ 'ค่าที่เป็นไปได้ต่อแถว' ({cfg.get('valid_values', '')}) หรืออ่านไม่ชัด",
                    ["แท็บ ② → เช็กช่อง 'ค่าที่เป็นไปได้ต่อแถว' ว่ามีค่าที่เกมให้ครบ", "แท็บ ① → ตั้งกรอบใหม่ให้ตัวเลขชัดขึ้น", DEBUG_HINT],
                    tab="goal", detail="\n".join(bad)))
        except (KeyError, ValueError):
            pass
    return out


def unreadable_problems(cfg, img, entries):
    """ปัญหาตอนอ่านค่าไม่ครบระหว่างสุ่ม: ใช้ผลวินิจฉัยถ้ามี ไม่งั้นใช้ข้อความทั่วไป"""
    probs = diagnose_capture(img, cfg, entries)
    if probs:
        return probs
    got = sum(1 for e in entries if str(e).strip())
    return [make_problem(
        "อ่านค่าจากกรอบไม่ครบ",
        f"อ่านได้ {got} รายการ แต่ต้องได้ {cfg['total_slots']} ช่อง ภาพที่จับได้ดูปกติ จึงน่าจะเป็นที่เกมกำลังเปลี่ยนภาพ หรือตัวอักษรอ่านยาก",
        ["แท็บ ③ → เพิ่ม 'รอให้ภาพนิ่ง' และ 'รอนานสุด'", "แท็บ ① → ตั้งกรอบอ่านค่าใหม่ แล้วกด 'ทดสอบอ่านค่า'", "ภาพที่อ่านไม่ได้ถูกเก็บไว้ในไฟล์ debug_fail.png ในโฟลเดอร์ BeeHappy ใต้ %LOCALAPPDATA%"],
        tab="setup", detail="\n".join(f"ช่อง {i}: {str(t).strip() or '(อ่านไม่ได้)'}" for i, t in enumerate(entries, 1)))]


def click_no_effect_problem(cfg, n):
    win = cfg["mode"] == "window"
    fix = ["เช็กว่าเกมไม่ได้ย้ายหน้าต่าง/เปลี่ยนความละเอียดหลังตั้งค่า แล้วกด 'ทดสอบคลิก' ดูว่าปุ่ม Reset ในเกมถูกกดจริงไหม",
           "แท็บ ① → การ์ด 'ปุ่ม Reset' กด 'ชี้ตำแหน่ง' ใหม่ให้ตรงปุ่มจริง",
           "ถ้าเกมมีหน้าต่างถามยืนยันหลังกด Reset ให้ตั้ง 'ปุ่มยืนยัน' ด้วย (แท็บ ①)",
           "เช็กว่ายังมีค่า Reset เหลือ และปุ่มไม่เป็นสีเทา",
           "ถ้าเกมแสดงผลช้า: แท็บ ③ → เพิ่ม 'รอนานสุด'"]
    if win:
        why = (f"คลิก Reset ติดกัน {n} ครั้ง แต่ภาพในกรอบอ่านค่าไม่เปลี่ยนเลย สาเหตุที่เจอบ่อย: เกมนี้ไม่รับคลิกแบบหลังวินโดว์, "
               "ตำแหน่งปุ่มไม่ตรง, หรือกรอบอ่านค่าไม่ได้ครอบส่วนที่เปลี่ยนจริง")
        fix = ["ลองเปลี่ยน 'โหมดการทำงาน' เป็น 'หน้าจอจริง' (แท็บ ①) เพราะบางเกมไม่รับคลิกที่ส่งเข้าไปหลังวินโดว์"] + fix
    else:
        why = (f"คลิก Reset ติดกัน {n} ครั้ง แต่ภาพในกรอบอ่านค่าไม่เปลี่ยนเลย สาเหตุที่เจอบ่อย: ตำแหน่งปุ่ม Reset ไม่ตรงปุ่มจริง, "
               "มีหน้าต่างอื่นบังเกม (โหมดหน้าจอจริงต้องเห็นเกมอยู่บนจอ), หรือกรอบอ่านค่าไม่ได้ครอบส่วนที่เปลี่ยนจริง")
        fix = ["ให้หน้าต่างเกมอยู่ด้านหน้าสุดและไม่มีอะไรบัง ตลอดเวลาที่สุ่ม"] + fix
    return make_problem(f"คลิก Reset แล้วภาพในกรอบไม่เปลี่ยน (ติดกัน {n} ครั้ง)", why, fix, tab="setup")


def max_reached_problem(cfg, resets, entries, best_score):
    lines = []
    if entries:
        lines.append("ข้อความที่อ่านได้ครั้งล่าสุด:")
        lines += [f"  ช่อง {i}: {str(t).strip() or '(อ่านไม่ได้)'}" for i, t in enumerate(entries, 1)]
    if best_score is not None:
        if cfg["profile"] in SUM_PROFILES or not cfg.get("goal_n"):
            lines.append(f"ผลรวมสูงสุดที่เคยได้: {fmt_num(best_score)}" + (f" (เป้า {fmt_num(cfg['goal_n'])})" if cfg.get("goal_n") else ""))
        else:
            lines.append(f"เจอเป้าหมายพร้อมกันได้สูงสุด: {fmt_num(best_score)} จาก {fmt_num(cfg['goal_n'])}")
    return make_problem(
        f"Reset ครบ {resets} ครั้งแล้ว แต่ยังไม่ได้ค่าที่ต้องการ",
        "โปรแกรมทำงานปกติ แต่ไม่เคยเจอผลที่ตรงเงื่อนไขเลย เกิดได้จาก (ก) เงื่อนไขหายากมากหรือตั้งสูงเกินไป "
        "(ข) ชื่อ/ตัวเลขที่พิมพ์ในแท็บ ② สะกดไม่ตรงกับที่ OCR อ่านได้จริง จึงไม่มีทางตรง",
        ["เทียบ 'ข้อความที่อ่านได้' ด้านล่าง (หรือในบันทึก) กับคำที่พิมพ์ไว้ในแท็บ ② ว่าสะกดตรงกันไหม",
         "ลองผ่อนเงื่อนไข เช่น เปลี่ยน '=' เป็น '≥' หรือเปลี่ยน 'ครบทุกเป้าหมาย' เป็น 'ใดอย่างหนึ่งก็พอ'",
         "ถ้าตั้งใจให้สุ่มต่อ: แท็บ ③ → เพิ่ม 'Reset สูงสุด' แล้วกดเริ่มใหม่"],
        tab="goal", detail="\n".join(lines))


def exception_problem(e, cfg=None):
    """แปลงข้อผิดพลาดของโปรแกรม (exception) เป็นคำอธิบายที่คนทั่วไปอ่านรู้เรื่อง"""
    msg = str(e).strip() or e.__class__.__name__
    name = e.__class__.__name__
    low = (name + " " + msg).lower()
    detail = f"{name}: {msg}"
    args = getattr(e, "args", None) or ()
    if "tesseractnotfound" in low or "tesseract is not installed" in low:
        return make_problem(
            "ไม่พบโปรแกรม Tesseract OCR",
            "โปรแกรมใช้ Tesseract อ่านตัวอักษรจากภาพ แต่หาไฟล์ tesseract.exe ไม่เจอ (อาจถูกลบหรือย้ายระหว่างใช้งาน)",
            ["แท็บ ① → กด 'เลือกไฟล์ tesseract.exe' แล้วชี้ไปที่ไฟล์ (ปกติอยู่ที่ C:\\Program Files\\Tesseract-OCR)",
             "ถ้ายังไม่ได้ติดตั้ง: ติดตั้ง Tesseract OCR ก่อน แล้วเปิดโปรแกรมใหม่"], tab="setup", detail=detail)
    if "failsafe" in low or "fail-safe" in low:
        return make_problem(
            "หยุดฉุกเฉิน: เมาส์ชนมุมซ้ายบนสุดของจอ",
            "ระบบความปลอดภัย (FailSafe) จะสั่งหยุดโปรแกรมทันทีเมื่อเมาส์ไปอยู่มุมซ้ายบนสุดของจอ ใช้เป็นปุ่มหยุดฉุกเฉิน",
            ["ถ้าตั้งใจหยุด: ไม่ต้องทำอะไร กด 'เริ่ม' ใหม่ได้เมื่อพร้อม",
             "ถ้าไม่ได้ตั้งใจ: อย่าขยับเมาส์ไปมุมซ้ายบนระหว่างสุ่ม และเช็กว่าปุ่ม Reset/ปุ่มยืนยันไม่ได้อยู่ชิดมุมนั้น"], sev="warn")
    if "ถูกย่อ" in msg or "ขนาดเป็น 0" in msg:
        return make_problem(
            "หน้าต่างเกมถูกย่อ",
            "โหมดหลังวินโดว์จับภาพจากหน้าต่างเกมโดยตรง ถ้าหน้าต่างถูกย่อ (minimize) จะไม่มีภาพให้อ่าน",
            ["คืนขนาดหน้าต่างเกมให้เห็นปกติ (เปิดโปรแกรมอื่นทับได้ แต่ห้ามกดย่อ) แล้วกดเริ่มใหม่"], tab="setup", detail=detail)
    if (args and args[0] == 1400) or "invalid window handle" in low:
        return make_problem(
            "หน้าต่างเกมหายไป (ปิด หรือเกมถูกเปิดใหม่)",
            "โปรแกรมจำหน้าต่างเกมที่เลือกไว้ไม่ได้แล้ว: เกมอาจถูกปิด หรือรีสตาร์ท ซึ่งทำให้ได้หน้าต่างใหม่",
            ["เปิดเกมให้พร้อม แล้วแท็บ ① → กด 'เลือกหน้าต่างเกม' ใหม่", "ตั้งปุ่ม/กรอบใหม่ถ้าตำแหน่งหน้าต่างเปลี่ยน"], tab="setup", detail=detail)
    if "screenshoterror" in low or "getdibits" in low or "bitblt" in low:
        return make_problem(
            "จับภาพหน้าจอไม่ได้",
            "ระบบไม่ยอมให้โปรแกรมจับภาพ: อาจกำลังล็อกหน้าจอ/สลับจอ หรือกรอบอ่านค่าอยู่นอกขอบเขตจอ",
            ["เช็กว่าจอไม่ได้ล็อกหรือหลับ แล้วกดเริ่มใหม่", "แท็บ ① → ตั้งกรอบอ่านค่าใหม่ถ้าเปลี่ยนจอหรือความละเอียด"], tab="setup", detail=detail)
    if e.__class__.__module__.startswith("cv2") or "(-215" in msg:
        return make_problem(
            "ประมวลผลภาพไม่ได้",
            "ภาพจากกรอบอ่านค่ามีขนาดผิดปกติ (เช่น ว่างหรือเป็น 0) มักเกิดจากกรอบอยู่นอกหน้าจอ/นอกหน้าต่างเกม",
            ["แท็บ ① → ตั้งกรอบอ่านค่าใหม่", DEBUG_HINT], tab="setup", detail=detail)
    return make_problem(
        "เกิดข้อผิดพลาดที่โปรแกรมไม่รู้จัก",
        msg,
        ["ลองกด 'เริ่ม' ใหม่อีกครั้ง", f"ถ้าเกิดซ้ำ ให้ส่งไฟล์ {os.path.basename(ERROR_LOG)} (กดปุ่ม 'เปิดโฟลเดอร์ log' ในแท็บ ③) กับข้อความในกล่องนี้ให้ผู้พัฒนา"],
        detail=detail)


def pace(cfg, base, ref):
    """หน่วงสั้นๆ ที่เคยตายตัว (เช่น รอระหว่างคลิกยืนยัน / รออ่านซ้ำ) ให้ขยับตามค่า 'รอให้ภาพนิ่ง' ที่ตั้งไว้
    ref = ค่า settle ของพรีเซ็ต 60 FPS (0.5) ที่ใช้เป็นค่ามาตรฐานเดิม: settle เท่ากับ ref ได้ base เท่าเดิม, ตั้งน้อยลงก็เร็วขึ้น, ตั้งมากขึ้นก็ช้าลง"""
    try:
        return max(0.03, base * float(cfg["settle"]) / ref)
    except Exception:
        return base


def wait_for_result(grabber, rect, before, cfg, stop_evt):
    """รอให้ภาพในกรอบเปลี่ยน (ผลสุ่มออก) แล้วรอให้นิ่ง
    คืน True = ภาพเปลี่ยนแล้ว · False = รอจนครบเวลาแล้วภาพไม่เปลี่ยนเลย (คลิกอาจไม่ได้ผล) · None = ถูกสั่งหยุด หรือขนาดภาพเปลี่ยน"""
    start = time.time()
    base = before.astype(np.int16)
    last, changed, stable_since = base, False, start
    # เพดานเวลา: ใช้ 'รอนานสุด' แต่ไม่ให้ตัดค่า 'รออย่างน้อย'/'รอให้ภาพนิ่ง' ที่ผู้ใช้ตั้งสูงกว่า (ไม่งั้นปรับเพิ่มแล้วเวลาไม่เปลี่ยน)
    deadline = max(cfg["max_wait"], cfg["min_wait"], cfg["settle"] + 0.25)
    while time.time() - start < deadline and not stop_evt.is_set():
        time.sleep(0.02)
        cur = grabber.grab(rect).astype(np.int16)
        if cur.shape != base.shape:
            return None
        if not changed:
            if np.abs(cur - base).mean() > 0.5:
                changed, last, stable_since = True, cur, time.time()
        else:
            if np.abs(cur - last).mean() > 0.2:
                last, stable_since = cur, time.time()
            elif time.time() - stable_since >= cfg["settle"] and time.time() - start >= cfg["min_wait"]:
                return True
    return None if stop_evt.is_set() else changed


def make_alert_wav(volume):
    """สร้างเสียงเตือน (ไฟล์ WAV ในหน่วยความจำ) ระดับเสียง 0-100 ปรับความดังด้วยขนาดคลื่นเสียง"""
    rate = 44100
    amp = 32767 * 0.9 * max(0, min(100, int(volume))) / 100.0
    parts = []
    for _ in range(2):
        for freq, dur in ((1175, 0.16), (1480, 0.16), (1760, 0.30)):
            n = int(rate * dur)
            t = np.arange(n) / rate
            env = np.minimum(1.0, np.minimum(t, dur - t) / 0.02)      # ไล่เสียงเข้า/ออก กันเสียงแตก
            parts.append((np.sin(2 * np.pi * freq * t) * env * amp).astype(np.int16))
            parts.append(np.zeros(int(rate * 0.04), dtype=np.int16))
        parts.append(np.zeros(int(rate * 0.25), dtype=np.int16))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.concatenate(parts).tobytes())
    return buf.getvalue()


def play_alert(sound_on=True, volume=70):
    """เล่นเสียงแจ้งเตือน (เล่นจนจบ ควรเรียกจากเธรดเบื้องหลัง) ปิดเสียง/ระดับ 0 = ไม่เล่น"""
    try:
        if not sound_on or int(volume) <= 0:
            return
        import winsound
        winsound.PlaySound(make_alert_wav(volume), winsound.SND_MEMORY | winsound.SND_NODEFAULT)
    except Exception:
        pass


def parse_slots(text, total):
    out = []
    for p in re.split(r"[,\s]+", text.strip()):
        if not p:
            continue
        if not p.isdigit() or not (1 <= int(p) <= total):
            raise ValueError(f"ช่อง '{p}' ไม่ถูกต้อง (ต้องเป็น 1 ถึง {total})")
        out.append(int(p))
    if not out:
        raise ValueError("ต้องระบุช่องที่ค้นหาอย่างน้อย 1 ช่อง เช่น 2,3")
    return sorted(set(out))


def make_filter(cb, var, options):
    """พิมพ์ในช่องเลือกสกิลแล้วกรองรายการให้เหลือเฉพาะที่มีคำนั้น"""
    def on_key(event):
        if event.keysym in ("Up", "Down", "Return", "Tab", "Escape", "Left", "Right"):
            return
        t = var.get().strip().lower()
        cb["values"] = [x for x in options if t in x.lower()] if t else options
    cb.bind("<KeyRelease>", on_key)


# ---------------------------------------------------------------- ตั้งค่า (ไฟล์เดียว เก็บทั้งสองโหมด)
def load_config():
    cfg = {"profile": "jade", "common": dict(DEFAULT_COMMON)}
    for k in PROFILE_ORDER:
        cfg[k] = default_profile(k)

    def merge(dst, src):
        for k, v in src.items():
            if k in dst:
                dst[k] = v

    def pad(key):
        if key in SUM_PROFILES:
            return
        n = PROFILES[key]["slots"]
        t = cfg[key]["targets"]
        while len(t) < n:
            t.append(new_target())
        del t[n:]

    saved_ver = 0
    try:
        saved = json.loads(store_get("settings", "settings_beehappy.json"))
        saved_ver = saved.get("preset_v", 0)
        if saved.get("profile") in PROFILES:
            cfg["profile"] = saved["profile"]
        merge(cfg["common"], saved.get("common", {}))
        for k in PROFILE_ORDER:
            merge(cfg[k], saved.get(k, {}))
    except Exception:
        # ยังไม่มีไฟล์ใหม่: ลองนำค่าเดิมจากโปรแกรมเก่าทั้ง 2 ตัวมาใช้
        for k, fn in LEGACY_FILES.items():
            try:
                with open(os.path.join(APP_DIR, fn), encoding="utf-8") as f:
                    old = json.load(f)
                merge(cfg[k], old)
                merge(cfg["common"], old)
            except Exception:
                pass
    for k in PROFILE_ORDER:
        pad(k)

    def untouched(targets):
        return all(not t.get("on") and not str(t.get("keywords", "")).strip()
                   and not str(t.get("value", "")).strip() for t in targets)

    # ไฟล์ตั้งค่าเก่า (ยังไม่เคยมีค่า Jade Luna ที่ตั้งเอง) -> ใส่ค่าเริ่มต้นใหม่ให้ 1 ครั้ง / ถ้าเคยตั้งไว้แล้วจะไม่ทับ
    def is_old_preset(targets):
        on = [(i, t.get("keywords", ""), t.get("cmp"), str(t.get("value", "")))
              for i, t in enumerate(targets) if t.get("on")]
        return on in OLD_PRESETS

    if saved_ver < PRESET_VERSION and (untouched(cfg["jade"]["targets"]) or is_old_preset(cfg["jade"]["targets"])):
        cfg["jade"]["targets"] = default_profile("jade")["targets"]

    # Weapon: ชื่อสเตตัสต้องเป็นหนึ่งในตัวเลือก และซิงก์ค่าที่ใช้อยู่ลง per_stat
    # (ไฟล์ตั้งค่าเก่าที่ยังไม่มี per_stat จะไม่เสียค่าผลรวม/ค่าต่อแถวที่เคยตั้งไว้)
    wp = cfg["weapon"]
    raw = wp.get("stat_name")
    name = raw if raw in WEAPON_STATS else next((n for n in WEAPON_STATS if _norm(n) == _norm(str(raw))), None)
    if name is None:                     # ชื่อที่เคยพิมพ์เองไม่ตรงตัวเลือกใด -> ใช้อันแรกพร้อมค่าตั้งต้นของมัน
        name = WEAPON_STAT_ORDER[0]
        wp.update(weapon_stat_defaults(name))
    wp["stat_name"] = name
    ps = wp["per_stat"] if isinstance(wp.get("per_stat"), dict) else {}
    for n in WEAPON_STAT_ORDER:
        if not isinstance(ps.get(n), dict):
            ps[n] = weapon_stat_defaults(n)
        for kk, vv in weapon_stat_defaults(n).items():
            ps[n].setdefault(kk, vv)
    ps[name] = {"target_sum": str(wp["target_sum"]), "cmp": wp["cmp"], "valid_values": str(wp["valid_values"])}
    wp["per_stat"] = ps

    cfg["preset_v"] = PRESET_VERSION
    return cfg



# =====================================================================================================
#  BeeHappy 2.0 · "Hive Console"  —  หน้าตาใหม่ทั้งหมด
#  หลักการ: หน้าต่างเดียวตลอดอายุโปรแกรม (ไม่มีรันเชอร์แยก) / วาดปุ่มด้วยเวกเตอร์ Canvas (ไม่ใช้รูปแคช)
#           จึงไม่เกิด  _tkinter.TclError: image "pyimageNN" does not exist  และ  invalid command name  อีก
# =====================================================================================================
PALETTES = {
    "light": dict(dark=False, bg="#FFF8E7", surface="#FFFFFF", surface2="#FFF1CC", field="#FFFBF0", line="#EBD9A6",
                  text="#3A2A10", muted="#8C7650", accent="#F5A700", accent_hi="#FFC53D", accent_dk="#B97A00",
                  on_accent="#2B1B00", rail="#2E2111", rail_fg="#F6E7C1",
                  ok="#238B52", ok_bg="#DDF3E5", warn="#B87400", warn_bg="#FFEFC2",
                  bad="#CF3D25", bad_bg="#FBE0DA", info="#2470BC", info_bg="#DCEBFA",
                  logbg="#2A1E0F", logfg="#F3E6C4"),
    "dark": dict(dark=True, bg="#15110B", surface="#1F1A12", surface2="#2B2416", field="#14100A", line="#3B3220",
                 text="#F7ECD3", muted="#A99A7B", accent="#FFB81F", accent_hi="#FFD060", accent_dk="#C98A00",
                 on_accent="#2A1A00", rail="#0C0905", rail_fg="#F3E3BB",
                 ok="#5BD68B", ok_bg="#1B3326", warn="#FFC042", warn_bg="#3A2E10",
                 bad="#FF7359", bad_bg="#3E1D17", info="#6DB3FF", info_bg="#16293D",
                 logbg="#0E0B07", logfg="#EBDDB8"),
}
PALETTE_LABELS = [("light", "☀  สว่าง"), ("dark", "☾  มืด")]
LOG_COL = {"ok": "#6EE09A", "warn": "#FFC042", "dim": "#8F8366", "info": "#7DBBFF"}

MODE_NOTES = {
    "jade": "แต่ละแถวผูกกับช่องเดียวกันในเกม · ต้องตรงครบทุกแถวที่เปิดพร้อมกัน",
    "lunahat": "ตั้งเป้าหมายครั้งเดียว ใช้เช็กทั้งฝั่งซ้าย (Pre) และขวา (Post) · ฝั่งไหนตรงครบก็เลือกฝั่งนั้น + Select",
    "rune": "สุ่มเฉพาะช่องที่เลือก สกิลจะออกช่องไหนก็ได้",
    "ancient": "อ่านเลข % ของทุกช่องมารวมกัน แล้วหยุดเมื่อผลรวมถึงเป้า",
    "weapon": "นับผลรวมสเตตัสที่เลือกในทุกแถว ออกแถวไหนก็ได้",
    "clothing": "พิมพ์คำ/ตัวเลขเอง · ค้นหาได้ทุกช่อง · มีผลรวมแยกให้เปิดเพิ่มได้",
}
TABS = [("setup", "①  เชื่อมกับเกม"), ("goal", "②  ตั้งเป้าหมาย"), ("pace", "③  ความเร็ว & ระบบ")]
CMP_SHORT = [("=", "ตรงเป๊ะ"), (">=", "ขึ้นไป ≥")]
CMP_CLOTH = [("=", "ล็อคเลข"), (">=", "ตั้งแต่…ขึ้นไป")]
LANCZOS = getattr(Image, "Resampling", Image).LANCZOS
SC = [1.0]      # ตัวคูณสเกลจอ (ตั้งค่าตอนสร้างหน้าต่างหลัก) ขนาดเป็นพิกเซลทุกจุดต้องผ่าน px()


def px(n):
    return int(round(n * SC[0]))


def load_theme():
    n = (store_get("theme", "theme_beehappy.txt") or "").strip().lower()
    return n if n in PALETTES else "light"


def save_theme(name):
    store_set("theme", name)


def dark_titlebar(win, dark=True):
    """แถบชื่อหน้าต่างให้เข้ากับธีม (Windows 10/11)"""
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
        for attr in (20, 19):
            v = ctypes.c_int(1 if dark else 0)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(v), 4) == 0:
                break
    except Exception:
        pass


def mixc(a, b, t):
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return "#%02x%02x%02x" % tuple(int(ra[i] + (rb[i] - ra[i]) * t) for i in range(3))


def rr(cv, x1, y1, x2, y2, r, **kw):
    """สี่เหลี่ยมมุมมน (polygon + smooth)"""
    r = max(0, min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


# ---------------------------------------------------------------- วิดเจ็ตวาดเอง (ไม่ใช้รูปภาพ จึงไม่มีปัญหา pyimage)
class Btn(tk.Canvas):
    """ปุ่มทรงหนา มีขอบล่าง (lip) กดแล้วยุบลง  kind: primary / danger / ghost / soft"""

    def __init__(self, parent, text, command, P, font, kind="primary", w=None, h=38):
        self.P, self.font_, self.kind, self.cmd = P, font, kind, command
        self.label, self.enabled, self.hover, self.down = text, True, False, False
        width = px(w) if w else (tkfont.Font(font=font).measure(text) + px(40))
        super().__init__(parent, width=width, height=px(h), bg=parent.cget("bg"), highlightthickness=0, bd=0, cursor="hand2")
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False, down=False))
        self.bind("<ButtonPress-1>", lambda e: self._set(down=True))
        self.bind("<ButtonRelease-1>", self._release)
        self.draw()

    def _set(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.draw()

    def _release(self, e):
        was = self.down
        self._set(down=False)
        if was and self.enabled and 0 <= e.x <= self.winfo_width() and 0 <= e.y <= self.winfo_height():
            self.cmd()

    def set_enabled(self, on):
        self.enabled = bool(on)
        try:
            tk.Canvas.configure(self, cursor="hand2" if on else "arrow")
        except tk.TclError:
            return
        self.draw()

    def set_text(self, text):
        self.label = text
        self.draw()

    def draw(self):
        try:
            self.delete("all")
            w, h = self.winfo_width(), self.winfo_height()
            if w < 8:
                w, h = int(self.cget("width")), int(self.cget("height"))
            P, k = self.P, self.kind
            lip = 0
            if not self.enabled:
                fill, fg, ol, dk = mixc(P["surface2"], P["bg"], .35), P["muted"], P["line"], P["line"]
            elif k == "primary":
                fill, fg, dk = (P["accent_hi"] if self.hover else P["accent"]), P["on_accent"], P["accent_dk"]
                ol, lip = fill, px(3)
            elif k == "danger":
                fill, fg, dk = mixc(P["bad"], "#ffffff", .12 if self.hover else 0), "#ffffff", mixc(P["bad"], "#000000", .35)
                ol, lip = fill, px(3)
            elif k == "ghost":
                fill, fg, ol, dk = (P["surface2"] if self.hover else P["surface"]), P["text"], P["line"], P["line"]
            else:
                fill, fg, ol, dk = (mixc(P["surface2"], P["accent"], .15) if self.hover else P["surface2"]), P["text"], P["surface2"], P["line"]
            top = px(2) if (self.down and lip) else 0
            if lip:
                rr(self, 1, 1 + lip, w - 1, h - 1, px(11), fill=dk, outline=dk)
            rr(self, 1, 1 + top, w - 1, h - 1 - lip + top, px(11), fill=fill, outline=ol)
            self.create_text(w / 2, (1 + top + h - 1 - lip + top) / 2, text=self.label, fill=fg, font=self.font_)
        except tk.TclError:
            pass


class Switch(tk.Canvas):
    def __init__(self, parent, var, P, w=44, h=24):
        super().__init__(parent, width=px(w), height=px(h), bg=parent.cget("bg"), highlightthickness=0, bd=0, cursor="hand2")
        self.var, self.P = var, P
        self._tid = var.trace_add("write", lambda *a: self.draw())
        self.bind("<Button-1>", lambda e: self.var.set(not bool(self.var.get())))
        self.bind("<Destroy>", self._gone)
        self.draw()

    def _gone(self, e):
        if e.widget is self:
            try:
                self.var.trace_remove("write", self._tid)
            except Exception:
                pass

    def draw(self):
        try:
            self.delete("all")
            P, on = self.P, bool(self.var.get())
            w, h = int(self.cget("width")), int(self.cget("height"))
            rr(self, 1, 1, w - 1, h - 1, h / 2, fill=P["accent"] if on else P["line"], outline=P["accent_dk"] if on else P["line"])
            x = w - h / 2 - 1 if on else h / 2 + 1
            self.create_oval(x - h / 2 + px(4), px(4), x + h / 2 - px(4), h - px(4), fill="#ffffff" if on else P["surface"], outline="")
        except tk.TclError:
            pass


class Seg(tk.Frame):
    """ตัวเลือกแบบแถบแบ่งช่อง  options = [(รหัส, ข้อความ)]  เก็บรหัสลงใน var"""

    def __init__(self, parent, var, options, P, font, on_change=None, pad=12):
        super().__init__(parent, bg=P["line"], padx=1, pady=1)
        self.var, self.P, self.on_change, self.btns = var, P, on_change, {}
        for code, text in options:
            lb = tk.Label(self, text=text, font=font, padx=pad, pady=5, cursor="hand2")
            lb.pack(side="left", padx=1)
            lb.bind("<Button-1>", lambda e, c=code: self.pick(c))
            self.btns[code] = lb
        self._tid = var.trace_add("write", lambda *a: self.paint())
        self.bind("<Destroy>", self._gone)
        self.paint()

    def _gone(self, e):
        if e.widget is self:
            try:
                self.var.trace_remove("write", self._tid)
            except Exception:
                pass

    def pick(self, code):
        if self.var.get() == code:
            return
        if self.on_change:
            self.on_change(code)
        self.var.set(code)

    def paint(self):
        try:
            cur = self.var.get()
            for code, lb in self.btns.items():
                on = code == cur
                lb.config(bg=self.P["accent"] if on else self.P["surface"],
                          fg=self.P["on_accent"] if on else self.P["muted"])
        except tk.TclError:
            pass


class Field(tk.Frame):
    """ช่องกรอกแบบมีเส้นขอบ ขอบเปลี่ยนเป็นสีเน้นตอนโฟกัส"""

    def __init__(self, parent, var, P, font, width=10, justify="left"):
        super().__init__(parent, bg=P["line"], padx=1, pady=1)
        self.P = P
        self.entry = tk.Entry(self, textvariable=var, width=width, justify=justify, font=font, relief="flat", bd=0,
                              bg=P["field"], fg=P["text"], insertbackground=P["text"], highlightthickness=0,
                              disabledbackground=P["surface2"], disabledforeground=P["muted"])
        self.entry.pack(fill="both", expand=True, ipady=px(5), ipadx=px(5))
        self.entry.bind("<FocusIn>", lambda e: self._ring(True))
        self.entry.bind("<FocusOut>", lambda e: self._ring(False))

    def _ring(self, on):
        try:
            self.config(bg=self.P["accent"] if on else self.P["line"])
        except tk.TclError:
            pass

    def set_enabled(self, on):
        try:
            self.entry.config(state="normal" if on else "disabled")
        except tk.TclError:
            pass


class HexBtn(tk.Canvas):
    """ปุ่มเลือกโหมดทรงหกเหลี่ยมบนแถบด้านซ้าย"""

    def __init__(self, parent, P, icon, title, command, font_icon, font_name):
        super().__init__(parent, width=px(92), height=px(96), bg=P["rail"], highlightthickness=0, bd=0, cursor="hand2")
        self.P, self.icon, self.title, self.cmd = P, icon, title, command
        self.fi, self.fn = font_icon, font_name
        self.selected, self.hover = False, False
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False))
        self.bind("<Button-1>", lambda e: self.cmd())
        self.draw()

    def _set(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.draw()

    def draw(self):
        try:
            self.delete("all")
            P, cx, cy, r = self.P, px(46), px(38), px(33)
            pts = []
            for k in range(6):
                a = math.radians(-90 + 60 * k)
                pts += [cx + r * math.cos(a), cy + r * math.sin(a)]
            if self.selected:
                fill, ol, fg, nm = P["accent"], P["accent_hi"], P["on_accent"], P["accent"]
            else:
                fill = mixc(P["rail"], P["rail_fg"], .16 if self.hover else .07)
                ol, fg, nm = mixc(P["rail"], P["rail_fg"], .35), P["rail_fg"], mixc(P["rail"], P["rail_fg"], .65)
            self.create_polygon(pts, fill=fill, outline=ol, width=px(2))
            self.create_text(cx, cy, text=self.icon, fill=fg, font=self.fi)
            self.create_text(cx, px(82), text=self.title, fill=nm, font=self.fn)
        except tk.TclError:
            pass


class Ring(tk.Canvas):
    """วงแหวนแสดงจำนวนรอบ: ส่วนโค้ง = ความคืบหน้าเข้าหาเป้า, จุดโคจร = กำลังทำงาน"""

    def __init__(self, parent, P, fam, dim=206):
        dim = px(dim)
        super().__init__(parent, width=dim, height=dim, bg=parent.cget("bg"), highlightthickness=0, bd=0)
        self.P, self.fam, self.dim = P, fam, dim
        self.angle, self.mode, self.num, self.cap, self.frac = 90.0, "idle", "0", "รอบ Reset", None
        self.draw()

    def set(self, num=None, cap=None, mode=None, frac="keep"):
        if num is not None:
            self.num = num
        if cap is not None:
            self.cap = cap
        if mode is not None:
            self.mode = mode
        if frac != "keep":
            self.frac = frac
        self.draw()

    def spin(self):
        if self.mode == "run":
            self.angle = (self.angle - 7) % 360
            self.draw()

    def draw(self):
        try:
            self.delete("all")
            P, c = self.P, self.dim / 2.0
            r = c - px(16)
            bw = px(12)
            box = (c - r, c - r, c + r, c + r)
            col = {"ok": P["ok"], "warn": P["warn"]}.get(self.mode, P["accent"])
            self.create_oval(*box, outline=P["line"], width=bw)
            if self.mode == "ok":
                self.create_oval(*box, outline=P["ok"], width=bw)
            elif self.frac:
                ext = -359.0 * max(0.0, min(1.0, self.frac))
                if abs(ext) > 1:
                    self.create_arc(*box, start=90, extent=ext, style="arc", outline=col, width=bw)
            if self.mode == "run":
                a = math.radians(self.angle)
                x, y = c + r * math.cos(a), c - r * math.sin(a)
                d = px(9)
                self.create_oval(x - d, y - d, x + d, y + d, fill=P["accent_hi"], outline=P["surface"], width=px(3))
            self.create_text(c, c - px(8), text=self.num, fill=P["text"], font=(self.fam, 40, "bold"))
            self.create_text(c, c + px(34), text=self.cap, fill=P["muted"], font=(self.fam, 10))
        except tk.TclError:
            pass


class Spark(tk.Canvas):
    """กราฟเส้นเล็ก: คะแนนของแต่ละรอบ (เส้นประ = เป้าหมาย)"""

    def __init__(self, parent, P, fam, h=70):
        super().__init__(parent, height=px(h), bg=parent.cget("bg"), highlightthickness=0, bd=0)
        self.P, self.fam, self.vals, self.goal = P, fam, [], None
        self.bind("<Configure>", lambda e: self.draw())

    def set(self, vals, goal=None):
        self.vals, self.goal = list(vals), goal
        self.draw()

    def draw(self):
        try:
            self.delete("all")
            P = self.P
            w, h = self.winfo_width(), self.winfo_height()
            if w < 20:
                return
            rr(self, 0, 0, w - 1, h - 1, px(10), fill=P["field"], outline=P["line"])
            if len(self.vals) < 2:
                self.create_text(w / 2, h / 2, text="กราฟคะแนนแต่ละรอบจะขึ้นเมื่อเริ่มสุ่ม", fill=P["muted"], font=(self.fam, 9))
                return
            top = max(max(self.vals), self.goal or 0, 1.0)
            pad = px(10)
            n = len(self.vals)

            def pt(i, v):
                return pad + (w - 2 * pad) * i / (n - 1), h - pad - (h - 2 * pad) * (v / top)
            if self.goal:
                gy = pt(0, self.goal)[1]
                self.create_line(pad, gy, w - pad, gy, fill=P["ok"], dash=(4, 3))
            pts = []
            for i, v in enumerate(self.vals):
                pts += list(pt(i, v))
            self.create_line(*pts, fill=P["accent_dk"], width=px(2), smooth=False)
            lx, ly = pt(n - 1, self.vals[-1])
            d = px(4)
            self.create_oval(lx - d, ly - d, lx + d, ly + d, fill=P["accent"], outline=P["surface"], width=px(2))
        except tk.TclError:
            pass


class Scroll(tk.Frame):
    """พื้นที่เลื่อนแนวตั้ง (เลื่อนด้วยล้อเมาส์ ผ่านตัวจัดการกลางของหน้าต่างหลัก)"""

    def __init__(self, parent, P):
        super().__init__(parent, bg=P["bg"])
        self.cv = tk.Canvas(self, bg=P["bg"], highlightthickness=0, bd=0, yscrollincrement=px(22))
        self.sb = tk.Scrollbar(self, orient="vertical", command=self.cv.yview)
        self.cv.configure(yscrollcommand=self.sb.set)
        self.sb.pack(side="right", fill="y")
        self.cv.pack(side="left", fill="both", expand=True)
        self.body = tk.Frame(self.cv, bg=P["bg"])
        self._win = self.cv.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.cv.configure(scrollregion=self.cv.bbox("all")))
        self.cv.bind("<Configure>", lambda e: self.cv.itemconfigure(self._win, width=e.width))
        self._scroll = self
        self.cv._scroll = self
        self.body._scroll = self

    def wheel(self, e):
        try:
            bb = self.cv.bbox("all")
            if bb and (bb[3] - bb[1]) > self.cv.winfo_height():
                self.cv.yview_scroll(-3 if e.delta > 0 else 3, "units")
        except tk.TclError:
            pass


class Tip:
    """คำอธิบายลอยเมื่อวางเมาส์"""

    def __init__(self, widget, text, P, font):
        self.w, self.text, self.P, self.font, self.tw, self.job = widget, text, P, font, None, None
        widget.bind("<Enter>", self.enter, add="+")
        widget.bind("<Leave>", self.leave, add="+")
        widget.bind("<ButtonPress>", self.leave, add="+")

    def enter(self, _e=None):
        self.leave()
        try:
            self.job = self.w.after(500, self.show)
        except tk.TclError:
            pass

    def leave(self, _e=None):
        try:
            if self.job:
                self.w.after_cancel(self.job)
        except Exception:
            pass
        self.job = None
        if self.tw is not None:
            try:
                self.tw.destroy()
            except Exception:
                pass
            self.tw = None

    def show(self):
        try:
            x, y = self.w.winfo_rootx() + 12, self.w.winfo_rooty() + self.w.winfo_height() + 6
            self.tw = tk.Toplevel(self.w)
            self.tw.wm_overrideredirect(True)
            self.tw.wm_geometry("+%d+%d" % (x, y))
            self.tw.attributes("-topmost", True)
            tk.Label(self.tw, text=self.text, bg=self.P["rail"], fg=self.P["rail_fg"], font=self.font, justify="left",
                     padx=10, pady=6, wraplength=px(340)).pack()
        except Exception:
            self.tw = None



# ---------------------------------------------------------------- หน้าต่างหลัก
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} {APP_VERSION}")
        try:
            SC[0] = max(1.0, min(2.5, self.winfo_fpixels("1i") / 96.0))
        except Exception:
            SC[0] = 1.0
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        ww, wh = min(px(1320), sw - 40), min(px(820), sh - 80)
        self.geometry(f"{ww}x{wh}+{max(0, (sw - ww) // 2)}+{max(0, (sh - wh) // 3)}")
        self.minsize(min(px(1120), sw - 40), min(px(660), sh - 100))
        fams = set(tkfont.families(self))
        self.fam = next((f for f in ("Leelawadee UI", "Segoe UI", "Tahoma") if f in fams), "TkDefaultFont")
        self.mono = "Consolas" if "Consolas" in fams else "Courier New"
        self.cfg = load_config()
        if LAUNCH_MODE[0] in PROFILE_ORDER:   # โหมดที่เลือกจากหน้า Launcher
            self.cfg["profile"] = LAUNCH_MODE[0]
        self.key = self.cfg["profile"] if self.cfg["profile"] in PROFILE_ORDER else "jade"
        self.theme = load_theme()
        self.P = PALETTES[self.theme]
        self.hwnd = None
        self.running = False
        self.msgs = queue.Queue()
        self.stop_evt = threading.Event()
        self.log_lines = collections.deque(maxlen=500)
        self.hist = collections.deque(maxlen=80)
        self.n_resets, self.best, self.last, self.goal = 0, None, None, None
        self.t0, self.t_end = None, None
        self.tab = "setup"
        self.pv, self.pages, self.goal_pages = {}, {}, {}
        self.anim = []
        self.anim_idx = 0
        self.hud = None
        self.capturing = False
        self._fps_busy = False
        self._hz = monitor_hz()
        self.gif_frames, self.anim_delay = load_gif(res_path(GIF_NAME))
        try:
            ico = res_path(ICO_NAME)
            if ico and os.name == "nt":
                self.iconbitmap(ico)
        except Exception:
            pass
        self.tess_ok = find_tesseract(self.cfg["common"].get("tesseract_path", ""))
        self.build()
        self.bind_all("<MouseWheel>", self.on_wheel)
        self.bind("<F5>", lambda e: None if self.running else self.start())
        self.bind("<F6>", lambda e: self.stop() if self.running else None)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        discord.configure(self.cfg["common"].get("discord_on", True), self.cfg["common"].get("discord_detail", True))
        discord.set(self.key, "idle")      # Discord: กำลังเล่น BeeHappy · โหมดนี้ · พร้อมใช้งาน
        self.after(100, self.poll)
        self.after(600, self.ui_tick)
        self.after(self.anim_delay, self.tick_anim)
        self.after(50, self.ring_tick)
        if UPDATE_URL and getattr(sys, "frozen", False):
            self.after(1800, self.check_update)
        if not self.tess_ok:
            self.log("⚠ ไม่พบ Tesseract OCR  ไปที่แท็บ ① แล้วกด 'เลือกไฟล์ tesseract.exe' หรือติดตั้ง Tesseract ก่อน")
        if not HAS_WIN32:
            self.log("ℹ ไม่พบไลบรารี pywin32 โหมดหลังวินโดว์จะใช้ไม่ได้ (pip install pywin32)")

    # ------------------------------------------------------------ ตัวช่วยพื้นฐาน
    @property
    def pc(self):
        return self.cfg[self.key]

    def fnt(self, size=10, bold=False):
        return (self.fam, size, "bold") if bold else (self.fam, size)

    def sv(self, value=""):
        return tk.StringVar(self, value=value)

    def lbl(self, parent, text, size=10, bold=False, muted=False, color=None, bg=None, **kw):
        P = self.P
        return tk.Label(parent, text=text, font=self.fnt(size, bold), bg=bg or parent.cget("bg"),
                        fg=color or (P["muted"] if muted else P["text"]), **kw)

    def btn(self, parent, text, cmd, kind="primary", w=None, h=36, size=10, tip=None):
        b = Btn(parent, text, cmd, self.P, self.fnt(size, True), kind=kind, w=w, h=h)
        if tip:
            Tip(b, tip, self.P, self.fnt(9))
        return b

    def card(self, parent, title, hint="", num=None):
        P = self.P
        outer = tk.Frame(parent, bg=P["line"])
        outer.pack(fill="x", padx=(0, 4), pady=(0, 14))
        inner = tk.Frame(outer, bg=P["surface"])
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        head = tk.Frame(inner, bg=P["surface"])
        head.pack(fill="x", padx=18, pady=(14, 2))
        if num:
            tk.Label(head, text=str(num), font=self.fnt(10, True), bg=P["accent"], fg=P["on_accent"], width=2).pack(side="left", padx=(0, 10))
        self.lbl(head, title, 12, True, bg=P["surface"]).pack(side="left")
        if hint:
            self.lbl(head, hint, 9, muted=True, bg=P["surface"]).pack(side="left", padx=(12, 0))
        body = tk.Frame(inner, bg=P["surface"])
        body.pack(fill="x", padx=18, pady=(8, 16))
        return body

    def sep(self, parent):
        tk.Frame(parent, bg=self.P["line"], height=1).pack(fill="x", pady=10)

    def combo(self, parent, var, values, width=26, state="normal"):
        cb = ttk.Combobox(parent, textvariable=var, values=values, width=width, style="Bee.TCombobox", state=state,
                          font=self.fnt(10))
        return cb

    def setup_ttk(self):
        P = self.P
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure("Bee.TCombobox", fieldbackground=P["field"], background=P["surface2"], foreground=P["text"],
                     arrowcolor=P["accent_dk"], bordercolor=P["line"], lightcolor=P["field"], darkcolor=P["field"],
                     selectbackground=P["field"], selectforeground=P["text"], padding=5)
        st.map("Bee.TCombobox", fieldbackground=[("disabled", P["surface2"])], foreground=[("disabled", P["muted"])],
               bordercolor=[("focus", P["accent"])], selectbackground=[("focus", P["field"])],
               selectforeground=[("focus", P["text"])])
        self.option_add("*TCombobox*Listbox.background", P["surface"])
        self.option_add("*TCombobox*Listbox.foreground", P["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", P["accent"])
        self.option_add("*TCombobox*Listbox.selectForeground", P["on_accent"])
        self.option_add("*TCombobox*Listbox.font", self.fnt(10))

    # ------------------------------------------------------------ สร้างหน้าตาทั้งหมด (เรียกซ้ำได้ตอนเปลี่ยนธีม)
    def build(self):
        P = self.P
        for w in self.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass
        self.anim = []
        self._chip_sig = None
        self.pages, self.goal_pages = {}, {}
        self.configure(bg=P["bg"])
        self.setup_ttk()
        self.make_vars()
        self.pv = {}
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=0)
        self.rowconfigure(0, weight=1)
        self.build_rail()
        self.build_main()
        self.build_deck()
        for k in PROFILE_ORDER:
            self.goal_pages[k] = self.build_goal(k)
        self.build_setup()
        self.build_pace()
        for log in self.log_lines:
            self.write_log(log)
        self.refresh_all()
        self.show_tab(self.tab)
        self.after(80, lambda: dark_titlebar(self, P["dark"]))

    def make_vars(self):
        com = self.cfg["common"]
        self.mode_var = self.sv(com.get("mode", "screen"))
        self.unread_var = self.sv(com.get("on_unreadable", "stop"))
        self.raw_var = tk.BooleanVar(self, value=bool(com.get("show_raw", True)))
        self.sound_var = tk.BooleanVar(self, value=bool(com.get("sound_on", True)))
        self.vol_var = tk.IntVar(self, value=int(com.get("volume", 70)))
        self.dc_on_var = tk.BooleanVar(self, value=bool(com.get("discord_on", True)))
        self.dc_detail_var = tk.BooleanVar(self, value=bool(com.get("discord_detail", True)))
        self.dc_on_var.trace_add("write", lambda *a: self.apply_discord())
        self.dc_detail_var.trace_add("write", lambda *a: self.apply_discord())
        self.speed_vars = {k: self.sv("%g" % com[k]) for k in SPEED_KEYS}
        self.speed_vars["max_resets"] = self.sv(str(com.get("max_resets", 3000)))
        self.fps_var = self.sv(SPEED_CUSTOM)
        for k in SPEED_KEYS:
            self.speed_vars[k].trace_add("write", self.sync_fps_label)
        self.sync_fps_label()
        self.mode_var.trace_add("write", lambda *a: self.refresh_all())

    # ------------------------------------------------------------ แถบซ้าย (หกเหลี่ยม)
    def build_rail(self):
        P = self.P
        rail = tk.Frame(self, bg=P["rail"], width=px(104))
        rail.grid(row=0, column=0, sticky="ns")
        rail.pack_propagate(False)
        if self.gif_frames:
            frames = tk_frames(self.gif_frames, px(62), P["rail"])
            lb = tk.Label(rail, image=frames[0], bg=P["rail"], bd=0)
            lb.pack(pady=(18, 4))
            self.anim.append((lb, frames))
        tk.Label(rail, text="BEE HAPPY", font=self.fnt(8, True), bg=P["rail"], fg=mixc(P["rail"], P["rail_fg"], .6)).pack(pady=(0, 14))
        self.hex = {}
        # โหมดเลือกจากหน้า Launcher เท่านั้น: แถบนี้โชว์โหมดปัจจุบัน (กดไม่ได้) + ปุ่มกลับไปเปลี่ยนโหมดที่ Launcher
        k = self.key
        hb = HexBtn(rail, P, PROFILES[k]["icon"], PROFILES[k]["name"],
                    lambda: self.banner("เปลี่ยนโหมดได้ที่หน้า Launcher · กดปุ่ม 'เปลี่ยนโหมด' ด้านล่าง", "info"),
                    (self.fam, 18), self.fnt(8, True))
        hb.pack(pady=(6, 1))
        self.hex[k] = hb
        tk.Frame(rail, bg=mixc(P["rail"], P["rail_fg"], .18), height=1, width=px(60)).pack(pady=(14, 10))
        back = HexBtn(rail, P, "⇄", "เปลี่ยนโหมด", self.back_to_launcher, (self.fam, 18), self.fnt(8, True))
        back.pack(pady=1)
        Tip(back, "กลับไปหน้า Launcher เพื่อเลือกโหมดใหม่", P, self.fnt(9))
        tk.Label(rail, text="v" + APP_VERSION, font=self.fnt(8), bg=P["rail"], fg=mixc(P["rail"], P["rail_fg"], .45)).pack(side="bottom", pady=12)

    # ------------------------------------------------------------ ส่วนกลาง (หัว + แท็บ + เวที)
    def build_main(self):
        P = self.P
        main = tk.Frame(self, bg=P["bg"])
        main.grid(row=0, column=1, sticky="nsew")
        hdr = tk.Frame(main, bg=P["bg"])
        hdr.pack(fill="x", padx=28, pady=(22, 4))
        hdr.columnconfigure(0, weight=1)
        self.lbl_title = tk.Label(hdr, font=self.fnt(24, True), bg=P["bg"], fg=P["text"], anchor="w")
        self.lbl_title.grid(row=0, column=0, sticky="w")
        self.lbl_ready = tk.Label(hdr, font=self.fnt(10, True), padx=14, pady=5)
        self.lbl_ready.grid(row=0, column=1, sticky="e")
        self.lbl_tag = tk.Label(hdr, font=self.fnt(10), bg=P["bg"], fg=P["muted"], anchor="w", justify="left")
        self.lbl_tag.grid(row=1, column=0, columnspan=2, sticky="w")
        self.chip_row = tk.Frame(main, bg=P["bg"])
        self.chip_row.pack(fill="x", padx=28, pady=(8, 6))
        self.chips = {}
        self.banner_host = tk.Frame(main, bg=P["bg"])
        self.banner_host.pack(fill="x")
        bar = tk.Frame(main, bg=P["bg"])
        bar.pack(fill="x", padx=28, pady=(6, 0))
        self.tab_lbls, self.tab_bars = {}, {}
        for name, text in TABS:
            f = tk.Frame(bar, bg=P["bg"])
            f.pack(side="left", padx=(0, 26))
            lb = tk.Label(f, text=text, font=self.fnt(11, True), bg=P["bg"], cursor="hand2")
            lb.pack()
            ul = tk.Frame(f, height=3, bg=P["bg"])
            ul.pack(fill="x", pady=(5, 0))
            lb.bind("<Button-1>", lambda e, n=name: self.show_tab(n))
            self.tab_lbls[name], self.tab_bars[name] = lb, ul
        tk.Frame(main, bg=P["line"], height=1).pack(fill="x", padx=28)
        self.stage = tk.Frame(main, bg=P["bg"])
        self.stage.pack(fill="both", expand=True, padx=(28, 20), pady=(14, 0))
        self.stage.rowconfigure(0, weight=1)
        self.stage.columnconfigure(0, weight=1)

    def show_tab(self, name):
        self.tab = name
        P = self.P
        for n in self.tab_lbls:
            on = n == name
            self.tab_lbls[n].config(fg=P["accent_dk"] if on else P["muted"])
            self.tab_bars[n].config(bg=P["accent"] if on else P["bg"])
        page = self.goal_pages[self.key] if name == "goal" else self.pages[name]
        page.tkraise()

    # ------------------------------------------------------------ แผงขวา (ควบคุมสด)
    def build_deck(self):
        P = self.P
        wrap = tk.Frame(self, bg=P["line"], width=px(392))
        wrap.grid(row=0, column=2, sticky="ns")
        wrap.pack_propagate(False)
        deck = tk.Frame(wrap, bg=P["surface"])
        deck.pack(fill="both", expand=True, padx=(1, 0))
        top = tk.Frame(deck, bg=P["surface"])
        top.pack(fill="x", padx=20, pady=(18, 0))
        if self.gif_frames:
            frames = tk_frames(self.gif_frames, px(54), P["surface"])
            lb = tk.Label(top, image=frames[0], bg=P["surface"], bd=0)
            lb.pack(side="left", padx=(0, 10))
            self.anim.append((lb, frames))
        col = tk.Frame(top, bg=P["surface"])
        col.pack(side="left", fill="x", expand=True)
        self.lbl(col, "ศูนย์ควบคุมการสุ่ม", 13, True, bg=P["surface"]).pack(anchor="w")
        self.lbl(col, "F5 เริ่ม  ·  F6 หยุด", 9, muted=True, bg=P["surface"]).pack(anchor="w")
        self.pill = tk.Label(deck, text="พร้อมใช้งาน", font=self.fnt(10, True), padx=12, pady=6, anchor="w", justify="left",
                             wraplength=px(330))
        self.pill.pack(fill="x", padx=20, pady=(14, 0))
        self.ring = Ring(deck, P, self.fam)
        self.ring.pack(pady=(10, 4))
        grid = tk.Frame(deck, bg=P["surface"])
        grid.pack(fill="x", padx=20)
        self.stat = {}
        for i, (k, title) in enumerate((("best", "ดีที่สุด"), ("last", "รอบล่าสุด"), ("rate", "รอบ/นาที"), ("time", "เวลา"))):
            cell = tk.Frame(grid, bg=P["surface2"], padx=10, pady=6)
            cell.grid(row=i // 2, column=i % 2, sticky="nsew", padx=(0, 6) if i % 2 == 0 else (6, 0), pady=3)
            grid.columnconfigure(i % 2, weight=1, uniform="stat")
            self.lbl(cell, title, 8, muted=True, bg=P["surface2"]).pack(anchor="w")
            v = tk.Label(cell, text="–", font=(self.fam, 14, "bold"), bg=P["surface2"], fg=P["text"])
            v.pack(anchor="w")
            self.stat[k] = v
        self.spark = Spark(deck, P, self.fam)
        self.spark.pack(fill="x", padx=20, pady=(8, 0))
        row = tk.Frame(deck, bg=P["surface"])
        row.pack(fill="x", padx=20, pady=(12, 0))
        self.btn_start = self.btn(row, "▶  เริ่มสุ่ม", self.start, "primary", h=50, size=12)
        self.btn_start.pack(side="left", fill="x", expand=True)
        self.btn_stop = self.btn(row, "■  หยุด", self.stop, "danger", w=96, h=50, size=11)
        self.btn_stop.pack(side="left", padx=(10, 0))
        self.btn_stop.set_enabled(False)
        lh = tk.Frame(deck, bg=P["surface"])
        lh.pack(fill="x", padx=20, pady=(14, 4))
        self.lbl(lh, "บันทึกการทำงาน", 10, True, bg=P["surface"]).pack(side="left")
        clr = self.lbl(lh, "ล้าง", 9, color=P["accent_dk"], bg=P["surface"], cursor="hand2")
        clr.pack(side="right")
        clr.bind("<Button-1>", lambda e: self.clear_log())
        box = tk.Frame(deck, bg=P["logbg"])
        box.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self.txt = tk.Text(box, height=6, bg=P["logbg"], fg=P["logfg"], font=(self.mono, 9), relief="flat", bd=0,
                           wrap="word", padx=10, pady=8, state="disabled", highlightthickness=0, insertbackground=P["logfg"])
        sb = tk.Scrollbar(box, command=self.txt.yview)
        self.txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.txt.pack(side="left", fill="both", expand=True)
        for tag, c in LOG_COL.items():
            self.txt.tag_configure(tag, foreground=c)
        self.set_running(self.running)

    # ------------------------------------------------------------ ① เชื่อมกับเกม
    def build_setup(self):
        P = self.P
        sc = Scroll(self.stage, P)
        sc.grid(row=0, column=0, sticky="nsew")
        self.pages["setup"] = sc
        body = sc.body

        b = self.card(body, "วิธีจับภาพและคลิก", "เลือกให้เหมาะกับเกมของคุณ", 1)
        seg = Seg(b, self.mode_var, [("screen", "หน้าจอจริง"), ("window", "หลังวินโดว์ (ทดลอง)")], P, self.fnt(10, True), pad=16)
        seg.pack(anchor="w")
        self.lbl(b, "หน้าจอจริง = คลิกด้วยเมาส์จริง ต้องเห็นเกมอยู่บนจอ  ·  หลังวินโดว์ = เปิดโปรแกรมอื่นทับเกมได้ (บางเกมจับภาพไม่ได้)",
                 9, muted=True, wraplength=px(640), justify="left").pack(anchor="w", pady=(8, 0))
        self.win_slot = tk.Frame(b, bg=P["surface"])
        self.win_slot.pack(fill="x")
        self.win_row = tk.Frame(self.win_slot, bg=P["surface"])
        self.win_row.pack(fill="x", pady=(10, 0))
        self.btn(self.win_row, "เลือกหน้าต่างเกม", self.pick_window, "ghost", h=34).pack(side="left")
        self.lbl_win = self.lbl(self.win_row, "ยังไม่ได้เลือก", 10, muted=True, bg=P["surface"])
        self.lbl_win.pack(side="left", padx=12)
        self.sep(b)
        tr = tk.Frame(b, bg=P["surface"])
        tr.pack(fill="x")
        self.lbl(tr, "Tesseract OCR", 10, True, bg=P["surface"]).pack(side="left")
        self.lbl_tess = self.lbl(tr, "", 10, bg=P["surface"])
        self.lbl_tess.pack(side="left", padx=12)
        self.btn(tr, "เลือกไฟล์ tesseract.exe", self.pick_tesseract, "ghost", h=34).pack(side="right")

        b = self.card(body, "ตำแหน่งบนหน้าจอ", "ตั้งแยกต่อโหมด · กดปุ่มแล้วชี้เมาส์ไปที่เป้าภายใน 4 วินาที", 2)
        self.tile_val = {}
        hat = self.key == "lunahat"

        def make_tiles(parent, specs, wrap):
            for i, (key, title, hint, buttons) in enumerate(specs):
                t = tk.Frame(parent, bg=P["surface2"], padx=14, pady=12)
                t.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
                parent.columnconfigure(i, weight=1, uniform="tile")
                self.lbl(t, title, 11, True, bg=P["surface2"]).pack(anchor="w")
                v = self.lbl(t, "ยังไม่ได้ตั้ง", 10, bg=P["surface2"], wraplength=px(wrap), justify="left")
                v.pack(anchor="w", pady=(6, 2))
                self.lbl(t, hint, 8, muted=True, bg=P["surface2"], wraplength=px(wrap), justify="left").pack(anchor="w", pady=(0, 10))
                r = tk.Frame(t, bg=P["surface2"])
                r.pack(anchor="w", side="bottom")
                for text, cmd, kind in buttons:
                    self.btn(r, text, cmd, kind, h=32, size=9).pack(side="left", padx=(0, 6))
                self.tile_val[key] = v

        tiles = tk.Frame(b, bg=P["surface"])
        tiles.pack(fill="x")
        make_tiles(tiles, [
            ("btn", "ปุ่ม Reset", "ปุ่มที่กดเพื่อสุ่มใหม่", [("ชี้ตำแหน่ง", self.cal_btn, "primary")]),
            ("confirm", "ปุ่มยืนยัน", "ไม่บังคับ — ใช้เมื่อเกมมีหน้าต่างถามซ้ำหลังกด Reset",
             [("ชี้ตำแหน่ง", self.cal_confirm, "ghost"), ("ล้าง", self.clear_confirm, "ghost")]),
            ("region", "กรอบฝั่งขวา · Post-changes" if hat else "กรอบอ่านค่า",
             "ชี้มุมซ้ายบน แล้วมุมขวาล่าง ครอบทุกแถวสเตตัส" + (" ฝั่งขวา (ค่าที่เพิ่งสุ่มได้)" if hat else ""),
             [("ตั้งกรอบ (2 จุด)", self.cal_region, "primary")]),
        ], 190)
        if hat:
            tiles2 = tk.Frame(b, bg=P["surface"])
            tiles2.pack(fill="x", pady=(10, 0))
            make_tiles(tiles2, [
                ("region_l", "กรอบฝั่งซ้าย · Pre", "ครอบทุกแถวฝั่งซ้าย (ค่าปัจจุบัน)", [("ตั้งกรอบ (2 จุด)", self.cal_region_l, "primary")]),
                ("pick_l", "จุดเลือกฝั่งซ้าย", "จุดที่คลิกเพื่อเลือกฝั่งซ้าย",
                 [("ชี้ตำแหน่ง", lambda: self.cal_point("pick_l", "ชี้ที่ฝั่งซ้าย (จุดที่คลิกเพื่อเลือก)"), "primary")]),
                ("pick_r", "จุดเลือกฝั่งขวา", "จุดที่คลิกเพื่อเลือกฝั่งขวา",
                 [("ชี้ตำแหน่ง", lambda: self.cal_point("pick_r", "ชี้ที่ฝั่งขวา (จุดที่คลิกเพื่อเลือก)"), "primary")]),
                ("select", "ปุ่ม Select", "ปุ่ม Select ที่กดยืนยันฝั่งที่เลือก",
                 [("ชี้ตำแหน่ง", lambda: self.cal_point("select", "ชี้ที่ปุ่ม Select"), "primary")]),
            ], 150)
            self.lbl(b, "ลำดับที่โปรแกรมทำ: กด Reset → อ่านค่าฝั่งขวา → ตรงเป้าหมาย? คลิกฝั่งขวา + Select แล้วหยุด · ไม่ตรง → เลือกฝั่ง + Select ตามที่ตั้งในแท็บ ② แล้ว Reset ต่อ",
                     9, muted=True, wraplength=px(700), justify="left").pack(anchor="w", pady=(10, 0))

        b = self.card(body, "ทดสอบก่อนเริ่ม", "แนะนำให้ทดสอบอ่านค่าทุกครั้งที่ย้ายหน้าต่างเกม", 3)
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        self.btn(r, "👁  ทดสอบอ่านค่า", self.test_read, "primary", h=38,
                 tip="อ่านค่าจากกรอบ 1 ครั้ง โดยไม่กด Reset (ไม่เสียค่า)").pack(side="left")
        self.btn(r, "🖱  ทดสอบคลิก 1 ครั้ง", self.test_click, "ghost", h=38,
                 tip="กด Reset จริง 1 ครั้งหลังหน่วง 3 วินาที (เสียค่า Reset จริง)").pack(side="left", padx=10)

    # ------------------------------------------------------------ ③ ความเร็ว & ระบบ
    def build_pace(self):
        P = self.P
        sc = Scroll(self.stage, P)
        sc.grid(row=0, column=0, sticky="nsew")
        self.pages["pace"] = sc
        body = sc.body
        fb = self.fnt(10, True)

        b = self.card(body, "ความเร็วให้เข้ากับเกม", "เลือก FPS ของเกม ระบบตั้งเวลากดและรอให้เอง", 1)
        r1 = tk.Frame(b, bg=P["surface"])
        r1.pack(anchor="w")
        names = list(SPEED_PRESETS)
        Seg(r1, self.fps_var, [(n, n.replace(" FPS", "")) for n in names[:4]], P, fb, on_change=self.apply_fps_preset, pad=14).pack(side="left")
        Seg(r1, self.fps_var, [(n, n.replace(" FPS", "")) for n in names[4:]] + [(SPEED_CUSTOM, SPEED_CUSTOM)], P, fb,
            on_change=self.apply_fps_preset, pad=14).pack(side="left", padx=8)
        r2 = tk.Frame(b, bg=P["surface"])
        r2.pack(fill="x", pady=(10, 0))
        self.btn(r2, "⚡ ตั้งตามความถี่จอของฉัน" + (f" ({self._hz} Hz)" if self._hz else ""), self.apply_fps_by_monitor, "ghost", h=34).pack(side="left")
        self.sep(b)
        g = tk.Frame(b, bg=P["surface"])
        g.pack(fill="x")
        items = [("click_hold", "กดค้างปุ่ม (วิ)"), ("settle", "รอให้ภาพนิ่ง (วิ)"), ("min_wait", "รออย่างน้อย (วิ)"),
                 ("max_wait", "รอนานสุด (วิ)"), ("max_resets", "Reset สูงสุด (ครั้ง)")]
        for i, (k, text) in enumerate(items):
            c = tk.Frame(g, bg=P["surface"])
            c.grid(row=0, column=i, sticky="w", padx=(0, 16))
            self.lbl(c, text, 9, muted=True, bg=P["surface"]).pack(anchor="w")
            Field(c, self.speed_vars[k], P, self.fnt(11), width=8, justify="center").pack(anchor="w", pady=(3, 0))

        b = self.card(body, "เมื่ออ่านค่าไม่ได้ / การแสดงผล", "", 2)
        Seg(b, self.unread_var, [("stop", "หยุดและแจ้งเตือน (ปลอดภัย)"), ("skip", "ข้ามแล้วสุ่มต่อ")], P, fb, pad=14).pack(anchor="w")
        rr_ = tk.Frame(b, bg=P["surface"])
        rr_.pack(anchor="w", pady=(12, 0))
        Switch(rr_, self.raw_var, P).pack(side="left")
        self.lbl(rr_, "  แสดงข้อความที่อ่านได้ของแต่ละรอบในบันทึก", 10, bg=P["surface"]).pack(side="left")

        b = self.card(body, "เสียงแจ้งเตือน", "ดังเมื่อได้ค่าที่ต้องการ", 3)
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        Switch(r, self.sound_var, P).pack(side="left")
        self.lbl(r, "  เปิดเสียง", 10, bg=P["surface"]).pack(side="left", padx=(0, 20))
        self.lbl(r, "ความดัง", 9, muted=True, bg=P["surface"]).pack(side="left")
        tk.Scale(r, from_=0, to=100, orient="horizontal", variable=self.vol_var, showvalue=False, length=200, sliderlength=18,
                 bg=P["surface"], troughcolor=P["line"], highlightthickness=0, bd=0, activebackground=P["accent"],
                 fg=P["text"]).pack(side="left", padx=10)
        self.btn(r, "▶ ลองเสียง", self.test_sound, "ghost", h=32, size=9).pack(side="left")

        b = self.card(body, "สถานะ Discord", "โชว์ว่ากำลังเล่น BeeHappy", 4)
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        Switch(r, self.dc_on_var, P).pack(side="left")
        self.lbl(r, "  แสดงสถานะบน Discord", 10, bg=P["surface"]).pack(side="left")
        self.dc_lbl = self.lbl(r, discord.status_text(), 9, muted=True, bg=P["surface"])
        self.dc_lbl.pack(side="right")
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x", pady=(10, 0))
        Switch(r, self.dc_detail_var, P).pack(side="left")
        self.lbl(r, "  โชว์โหมด เป้าหมาย และจำนวน Reset", 10, bg=P["surface"]).pack(side="left")
        self.lbl(b, "ปิดข้อนี้ = โชว์แค่ \"กำลังใช้งานโปรแกรม\" ไม่บอกว่าใช้โหมดไหน", 9, muted=True, bg=P["surface"]).pack(anchor="w", pady=(6, 0))
        self.after(1500, self.dc_refresh)

        b = self.card(body, "ระบบ", "", 5)
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        self.lbl(r, "ธีม", 10, True, bg=P["surface"]).pack(side="left", padx=(0, 12))
        self.theme_var = self.sv(self.theme)
        Seg(r, self.theme_var, PALETTE_LABELS, P, fb, on_change=self.set_theme, pad=16).pack(side="left")
        self.sep(b)
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        self.lbl(r, "สิทธิ์ผู้ดูแล (Administrator)", 10, True, bg=P["surface"]).pack(side="left")
        adm = is_admin()
        self.lbl(r, "✓ รันอยู่" if adm else "ไม่ได้รันแบบ Administrator", 10, color=P["ok"] if adm else P["muted"], bg=P["surface"]).pack(side="left", padx=12)
        if not adm:
            self.btn(r, "รีสตาร์ทเป็น Administrator", self.restart_as_admin, "ghost", h=32, size=9,
                     tip="ต้องใช้เมื่อเกมรันด้วยสิทธิ์สูงกว่า แล้วส่งคลิกเข้าเกมไม่ได้").pack(side="right")
        self.sep(b)
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        self.lbl(r, f"BeeHappy v{APP_VERSION}", 10, True, bg=P["surface"]).pack(side="left")
        self.btn(r, "ตรวจหาอัปเดต", lambda: self.check_update(True), "ghost", h=32, size=9).pack(side="right")
        self.btn(r, "เปิดโฟลเดอร์ log / ภาพ debug", self.open_folder, "ghost", h=32, size=9).pack(side="right", padx=8)

    # ------------------------------------------------------------ ② ตั้งเป้าหมาย (แยกตามโหมด)
    def build_goal(self, key):
        P, pf, pc = self.P, PROFILES[key], self.cfg[key]
        sc = Scroll(self.stage, P)
        sc.grid(row=0, column=0, sticky="nsew")
        body = sc.body
        v = {"rows": [], "maxes": []}
        self.pv[key] = v
        fb, fn = self.fnt(10, True), self.fnt(10)
        b = self.card(body, "เงื่อนไขที่ต้องการ", MODE_NOTES[key])

        top = tk.Frame(b, bg=P["surface"])
        top.pack(fill="x")
        self.lbl(top, "จำนวนช่องทั้งหมดในกรอบ", 10, bg=P["surface"]).pack(side="left")
        v["total"] = self.sv(str(pc["total_slots"]))
        Field(top, v["total"], P, self.fnt(11), width=4, justify="center").pack(side="left", padx=10)
        if key in ("rune", "clothing"):
            self.lbl(top, "ช่องที่ค้นหา (คั่นด้วย , )", 10, bg=P["surface"]).pack(side="left", padx=(20, 0))
            v["slots"] = self.sv(pc["search_slots"])
            Field(top, v["slots"], P, self.fnt(11), width=8, justify="center").pack(side="left", padx=10)

        if key in ("rune", "clothing"):
            goals = [("any", "เจอเป้าหมายใดอย่างหนึ่งก็พอ")] + ([("two", "ได้ 2 ใน 3 เป้าหมาย (คนละบรรทัด)")] if key == "clothing" else []) + [("all", "ครบทุกเป้าหมาย (คนละช่อง)")]
            gr = tk.Frame(b, bg=P["surface"])
            gr.pack(fill="x", pady=(12, 0))
            self.lbl(gr, "หยุดเมื่อ", 10, bg=P["surface"]).pack(side="left", padx=(0, 12))
            v["goal"] = self.sv(pc["goal"])
            Seg(gr, v["goal"], goals, P, fb, pad=12).pack(side="left")

        if key == "ancient":
            self.sep(b)
            g = tk.Frame(b, bg=P["surface"])
            g.pack(fill="x")
            self.lbl(g, "ผลรวม % ที่ต้องการ", 10, bg=P["surface"]).grid(row=0, column=0, sticky="w", pady=5)
            v["sum"] = self.sv(str(pc["target_sum"]))
            Field(g, v["sum"], P, self.fnt(11), width=8, justify="center").grid(row=0, column=1, padx=10)
            v["cmp"] = self.sv(pc["cmp"])
            Seg(g, v["cmp"], CMP_SHORT, P, fb).grid(row=0, column=2)
            self.lbl(g, "แต่ละช่องอย่างน้อย (ว่างได้)", 10, bg=P["surface"]).grid(row=1, column=0, sticky="w", pady=5)
            v["min_each"] = self.sv(str(pc["min_each"]))
            Field(g, v["min_each"], P, self.fnt(11), width=8, justify="center").grid(row=1, column=1, padx=10)
            self.lbl(g, "ค่าต่อช่องที่ยอมรับ (กัน OCR เพี้ยน)", 10, bg=P["surface"]).grid(row=2, column=0, sticky="w", pady=5)
            rg = tk.Frame(g, bg=P["surface"])
            rg.grid(row=2, column=1, columnspan=2, sticky="w", padx=10)
            v["row_min"], v["row_max"] = self.sv(str(pc["row_min"])), self.sv(str(pc["row_max"]))
            Field(rg, v["row_min"], P, self.fnt(11), width=5, justify="center").pack(side="left")
            self.lbl(rg, "  ถึง  ", 10, bg=P["surface"]).pack(side="left")
            Field(rg, v["row_max"], P, self.fnt(11), width=5, justify="center").pack(side="left")
            hint = ("ตัวอย่าง: ช่องละ 1–30 อยากได้ผลรวม 3 ช่อง ≥ 50 → ใส่ 50 แล้วเลือก 'ขึ้นไป ≥'\n"
                    "ถ้าอ่านเลขได้นอกช่วงที่ยอมรับ (เช่น OCR อ่านผิดเป็น 149) จะอ่านซ้ำ ไม่นับเป็นผลลัพธ์")
        elif key == "weapon":
            self.sep(b)
            g = tk.Frame(b, bg=P["surface"])
            g.pack(fill="x")
            self.lbl(g, "สเตตัสที่นับ", 10, bg=P["surface"]).grid(row=0, column=0, sticky="w", pady=5)
            v["stat_name"] = self.sv(pc["stat_name"])
            v["cur"] = pc["stat_name"]
            Seg(g, v["stat_name"], [(n, n) for n in WEAPON_STAT_ORDER], P, fb, on_change=self.weapon_pick_stat, pad=14).grid(
                row=0, column=1, columnspan=2, sticky="w", padx=10)
            self.lbl(g, "ผลรวมที่ต้องการ", 10, bg=P["surface"]).grid(row=1, column=0, sticky="w", pady=5)
            v["sum"] = self.sv(str(pc["target_sum"]))
            Field(g, v["sum"], P, self.fnt(11), width=8, justify="center").grid(row=1, column=1, padx=10, sticky="w")
            v["cmp"] = self.sv(pc["cmp"])
            Seg(g, v["cmp"], CMP_SHORT, P, fb).grid(row=1, column=2, sticky="w")
            self.lbl(g, "ค่าที่เป็นไปได้ต่อแถว", 10, bg=P["surface"]).grid(row=2, column=0, sticky="w", pady=5)
            v["valid_values"] = self.sv(str(pc["valid_values"]))
            Field(g, v["valid_values"], P, self.fnt(11), width=26).grid(row=2, column=1, columnspan=2, padx=10, sticky="w")
            hint = ("เลือกนับได้ 3 แบบ กดสลับไปมาได้ — แต่ละแบบจำ 'ผลรวม' กับ 'ค่าที่เป็นไปได้ต่อแถว' ของตัวเองแยกกัน\n"
                    "ออกแถวไหนก็ได้ โปรแกรมนับรวมเฉพาะแถวที่เป็นสเตตัสที่เลือก (แถวอื่นนับเป็น 0)\n"
                    "ตัวอย่าง: ต้องการผลรวม 300 ขึ้นไป → ใส่ 300 แล้วเลือก 'ขึ้นไป ≥'\n"
                    "ถ้าอ่านเลขได้ไม่ตรงกับ 'ค่าที่เป็นไปได้' จะอ่านซ้ำ ไม่นับเป็นผลลัพธ์ (กัน OCR เพี้ยน)")
        else:
            self.sep(b)
            self.build_rows(b, key, pc, v)
            if key == "clothing":
                self.build_clothing_sum(body, pc, v)
            if key == "lunahat":
                self.build_hat_options(body, pc, v)
            hint = {
                "lunahat": ("ตั้งเหมือน Jade Luna: แถว 1 = แถวบนสุดของทั้งสองฝั่ง ... แถว 6 = แถวล่างสุด\n"
                            "ใส่คำ เช่น Dreamy หรือ Main Skill  +  ค่าตัวเลข เช่น 100 → แถวนั้นต้องเป็นสเตตัสนั้นและมีค่านั้น\n"
                            "แถวที่เป็นตัวเลข 2 ค่า (เช่น Attk Power +100000 Magic Attk +100000) โปรแกรมเทียบกับค่าท้ายสุดของแถว\n"
                            "ฝั่งไหนตรงครบทุกแถวที่เปิดก่อน โปรแกรมจะคลิกเลือกฝั่งนั้น แล้วกด Select ให้เอง"),
                "jade": ("คำที่ต้องเจอ = Magic Def → บรรทัดนั้นต้องเป็นสเตตัส Magic Def\n"
                         "คำที่ต้องเจอ = 2nd|Spec → เจอ 2nd หรือ Spec อย่างใดอย่างหนึ่งก็ผ่าน\n"
                         "ค่าตัวเลข: เว้นว่าง = ไม่สนค่า / ใส่ 150 = ต้องได้ +150 พอดี\n"
                         "เว้นคำไว้แต่ใส่ค่า = เช็กแต่ตัวเลข · เว้นว่างทั้งคู่ = ไม่เช็กแถวนั้น"),
                "rune": ("เปิดสวิตช์ → เลือกสกิล (พิมพ์เพื่อกรองรายการได้) → ค่าเว้นว่าง = ไม่สนตัวเลข\n"
                         "อยากได้สกิล A หรือ B อย่างใดอย่างหนึ่ง: เปิด 2 แถว แล้วเลือก 'เจอเป้าหมายใดอย่างหนึ่งก็พอ'"),
                "clothing": ("ล็อคเลข = ต้องได้เลขนั้นพอดี · ตั้งแต่…ขึ้นไป = เลขนั้นขึ้นไป (ใส่ 'ถึง' = จำกัดเป็นช่วง)\n"
                             "อยากได้ 'คำเดียวกันออก 2 บรรทัด' ให้ใส่คำเดียวกันใน 2 แถว แล้วเลือก 2 ใน 3\n"
                             "ผลรวม: เปิดกล่องด้านล่างเพื่อรวมค่าทุกช่อง (ใส่คำ = นับเฉพาะบรรทัดที่มีคำนั้น)"),
            }[key]
        tg = tk.Label(b, text="▸ วิธีใช้และตัวอย่าง", font=self.fnt(9, True), bg=P["surface"], fg=P["accent_dk"], cursor="hand2")
        tg.pack(anchor="w", pady=(12, 0))
        hb = tk.Label(b, text=hint, font=self.fnt(9), bg=P["info_bg"], fg=P["info"], justify="left", anchor="w", padx=12, pady=8, wraplength=px(640))

        def toggle(_e=None, tg=tg, hb=hb):
            if hb.winfo_ismapped():
                hb.pack_forget()
                tg.config(text="▸ วิธีใช้และตัวอย่าง")
            else:
                hb.pack(fill="x", pady=(6, 0))
                tg.config(text="▾ วิธีใช้และตัวอย่าง")
        tg.bind("<Button-1>", toggle)

        sm = tk.Frame(body, bg=P["accent"], padx=1, pady=1)
        sm.pack(fill="x", padx=(0, 4), pady=(0, 14))
        smi = tk.Frame(sm, bg=P["surface2"])
        smi.pack(fill="x")
        self.lbl(smi, "สรุปเงื่อนไข", 9, True, color=P["accent_dk"], bg=P["surface2"]).pack(anchor="w", padx=14, pady=(8, 0))
        v["summary"] = tk.Label(smi, text="", font=self.fnt(10), bg=P["surface2"], fg=P["text"], justify="left", anchor="w",
                                wraplength=px(640))
        v["summary"].pack(fill="x", padx=14, pady=(2, 10))
        return sc

    def build_hat_options(self, body, pc, v):
        P = self.P
        b = self.card(body, "เมื่อรอบนี้ยังไม่ตรงเป้าหมาย", "เกมให้เลือกฝั่ง + กด Select ก่อนจึงจะ Reset ต่อได้")
        cur = pc.get("on_fail", "left")
        v["on_fail"] = self.sv(cur if cur in dict(HAT_FAIL_LABELS) else "left")
        Seg(b, v["on_fail"], HAT_FAIL_LABELS, P, self.fnt(10, True), pad=10).pack(anchor="w")
        self.lbl(b, "เก็บฝั่งซ้าย = คลิกฝั่งซ้าย + Select (ของเดิมไม่เปลี่ยน ปลอดภัยสุด)  ·  เก็บฝั่งที่ดีกว่า = เลือกฝั่งที่ตรงเป้าหมายมากแถวกว่า (เท่ากัน = ซ้าย)\n"
                    "เก็บฝั่งขวา = เอาค่าใหม่ทุกครั้ง  ·  ไม่เลือก = ข้ามขั้นเลือกฝั่ง กด Reset ต่อเลย (ใช้ถ้าเกมอนุญาต)\n"
                    "เมื่อฝั่งใดตรงเป้าหมาย โปรแกรมจะเลือกฝั่งนั้น + กด Select แล้วหยุดให้เองเสมอ ไม่ว่าตั้งข้อนี้เป็นอะไร",
                 9, muted=True, wraplength=px(640), justify="left").pack(anchor="w", pady=(10, 0))

    def build_rows(self, b, key, pc, v):
        P, pf = self.P, PROFILES[key]
        fb = self.fnt(9, True)
        g = tk.Frame(b, bg=P["surface"])
        g.pack(fill="x")
        g.columnconfigure(2, weight=1)
        heads = {"jade": ["เปิด", "แถว", "คำที่ต้องเจอ  ( | = หรือ )", "", "ค่าตัวเลข", ""],
                 "lunahat": ["เปิด", "แถว", "คำที่ต้องเจอ  ( | = หรือ )", "", "ค่าตัวเลข", ""],
                 "rune": ["เปิด", "#", "สกิลที่ต้องการ", "เงื่อนไขค่า", "ค่า", ""],
                 "clothing": ["เปิด", "#", "คำที่ต้องเจอ  ( | = หรือ )", "เงื่อนไขค่า", "ค่า / ต่ำสุด", "ถึง"]}[key]
        for c, t in enumerate(heads):
            self.lbl(g, t, 8, muted=True, bg=P["surface"]).grid(row=0, column=c, sticky="w", padx=4)
        for i, t in enumerate(pc["targets"][:pf["slots"]]):
            on = tk.BooleanVar(self, value=bool(t["on"]))
            kw, val = self.sv(t["keywords"]), self.sv(t["value"])
            cmp_ = self.sv(t["cmp"] if t["cmp"] in ("=", ">=") else "=")
            mx = self.sv(str(t.get("max", "")))
            r = i + 1
            Switch(g, on, P).grid(row=r, column=0, padx=(2, 10), pady=6)
            tk.Label(g, text=str(i + 1), font=self.fnt(9, True), bg=P["accent"], fg=P["on_accent"], width=3, pady=2).grid(row=r, column=1, padx=4)
            if key == "rune":
                cb = self.combo(g, kw, pf["options"], width=24)
                cb.grid(row=r, column=2, padx=6, sticky="ew")
                make_filter(cb, kw, pf["options"])
            else:
                Field(g, kw, P, self.fnt(10), width=26).grid(row=r, column=2, padx=6, sticky="ew")
            if key not in JADE_LIKE:
                Seg(g, cmp_, CMP_CLOTH if key == "clothing" else CMP_SHORT, P, self.fnt(9, True), pad=8).grid(row=r, column=3, padx=6)
            vf = Field(g, val, P, self.fnt(10), width=8, justify="center")
            vf.grid(row=r, column=4, padx=6)
            if key == "clothing":
                mf = Field(g, mx, P, self.fnt(10), width=8, justify="center")
                mf.grid(row=r, column=5, padx=6)

                def sync(*_a, cmp_=cmp_, mf=mf):
                    mf.set_enabled(cmp_.get() == ">=")
                cmp_.trace_add("write", sync)
                sync()
            v["rows"].append((on, kw, cmp_, val))
            v["maxes"].append(mx)

    def build_clothing_sum(self, body, pc, v):
        P = self.P
        b = self.card(body, "ผลรวมของทุกช่อง", "ทำงานแยกจาก 'หยุดเมื่อ' ด้านบน")
        v["sum_on"] = tk.BooleanVar(self, value=bool(pc.get("sum_on", False)))
        v["sum_target"] = self.sv(str(pc.get("sum_target", "200")))
        v["sum_cmp"] = self.sv(pc.get("sum_cmp", ">="))
        v["sum_kw"] = self.sv(str(pc.get("sum_kw", "")))
        v["combine"] = self.sv(pc.get("combine", "any"))
        r = tk.Frame(b, bg=P["surface"])
        r.pack(fill="x")
        Switch(r, v["sum_on"], P).pack(side="left")
        self.lbl(r, "  เปิดใช้ผลรวม", 10, True, bg=P["surface"]).pack(side="left")
        g = tk.Frame(b, bg=P["surface"])
        g.pack(fill="x", pady=(10, 0))
        self.lbl(g, "ผลรวมที่ต้องการ", 10, bg=P["surface"]).grid(row=0, column=0, sticky="w", pady=5)
        f1 = Field(g, v["sum_target"], P, self.fnt(11), width=8, justify="center")
        f1.grid(row=0, column=1, padx=10)
        Seg(g, v["sum_cmp"], CMP_SHORT, P, self.fnt(10, True)).grid(row=0, column=2, sticky="w")
        self.lbl(g, "นับเฉพาะบรรทัดที่มีคำ", 10, bg=P["surface"]).grid(row=1, column=0, sticky="w", pady=5)
        f2 = Field(g, v["sum_kw"], P, self.fnt(10), width=26)
        f2.grid(row=1, column=1, columnspan=2, padx=10, sticky="w")
        self.lbl(g, "ใช้ร่วมกับเงื่อนไขด้านบน", 10, bg=P["surface"]).grid(row=2, column=0, sticky="w", pady=5)
        Seg(g, v["combine"], [("any", "ผ่านอย่างใดอย่างหนึ่งก็หยุด"), ("all", "ต้องผ่านทั้ง 2 อย่าง")], P, self.fnt(10, True), pad=10).grid(
            row=2, column=1, columnspan=3, padx=10, sticky="w")

        def sync(*_a):
            on_ = bool(v["sum_on"].get())
            f1.set_enabled(on_)
            f2.set_enabled(on_)
        v["sum_on"].trace_add("write", sync)
        sync()

    # ------------------------------------------------------------ สถานะ / ความพร้อม
    def window_ok(self):
        try:
            return bool(HAS_WIN32 and self.hwnd and win32gui.IsWindow(self.hwnd))
        except Exception:
            return False

    def goal_ready(self):
        c = self.cfg[self.key]
        try:
            if self.key in SUM_PROFILES:
                return True
            if self.key in JADE_LIKE:
                return any(jade_active(t) for t in c["targets"])
            if self.key == "clothing":
                return any(jade_active(t) for t in c["targets"]) or bool(c.get("sum_on"))
            return any(t["on"] for t in c["targets"])
        except Exception:
            return False

    def readiness(self):
        c = self.pc
        items = [("Tesseract", bool(self.tess_ok)), ("ปุ่ม Reset", bool(c["btn"])), ("กรอบอ่านค่า", bool(c["region"]))]
        if self.mode_var.get() == "window":
            items.append(("หน้าต่างเกม", self.window_ok()))
        if self.key == "lunahat":
            items.append(("กรอบฝั่งซ้าย", bool(c.get("region_l"))))
            items.append(("จุดเลือกซ้าย/ขวา", bool(c.get("pick_l") and c.get("pick_r"))))
            items.append(("ปุ่ม Select", bool(c.get("select"))))
        items.append(("เป้าหมาย", self.goal_ready()))
        return items

    def refresh_all(self):
        """อัปเดตหัวข้อ ชิปความพร้อม แถบข้าง และข้อความในแท็บ ① ตามโหมดปัจจุบัน"""
        P, key = self.P, self.key
        try:
            self.lbl_title.config(text=f"{PROFILES[key]['icon']}  {PROFILES[key]['name']}")
            self.lbl_tag.config(text=PROFILES[key]["tagline"])
            for k, hb in self.hex.items():
                hb.selected = k == key
                hb.draw()
            items = self.readiness()
            sig = (key, tuple(items))
            if sig != getattr(self, "_chip_sig", None):
                self._chip_sig = sig
                for w in self.chip_row.winfo_children():
                    w.destroy()
                for name, ok in items:
                    tk.Label(self.chip_row, text=("✓ " if ok else "○ ") + name, font=self.fnt(9, True), bg=P["ok_bg"] if ok else P["surface2"],
                             fg=P["ok"] if ok else P["muted"], padx=10, pady=3).pack(side="left", padx=(0, 6))
            miss = sum(1 for _, ok in items if not ok)
            self.lbl_ready.config(text="พร้อมเริ่ม ✓" if not miss else f"ยังขาด {miss} อย่าง",
                                  bg=P["ok_bg"] if not miss else P["warn_bg"], fg=P["ok"] if not miss else P["warn"])
            self.lbl_tess.config(text="✓ พบแล้ว" if self.tess_ok else "✗ ยังไม่พบ", fg=P["ok"] if self.tess_ok else P["bad"])
            if self.mode_var.get() == "window":
                self.win_row.pack(fill="x", pady=(10, 0))
            else:
                self.win_row.pack_forget()
            c = self.pc
            self.set_tile("btn", c["btn"], lambda p: f"✓  {p[0]}, {p[1]}")
            self.set_tile("confirm", c["confirm"], lambda p: f"✓  {p[0]}, {p[1]}", "ไม่ใช้")
            self.set_tile("region", c["region"], lambda r: f"✓  {r['width']}×{r['height']}  @ ({r['left']}, {r['top']})")
            self.set_tile("region_l", c.get("region_l"), lambda r: f"✓  {r['width']}×{r['height']}  @ ({r['left']}, {r['top']})")
            for k_ in ("pick_l", "pick_r", "select"):
                self.set_tile(k_, c.get(k_), lambda p: f"✓  {p[0]}, {p[1]}")
            for name, lb in self.tab_lbls.items():
                base = dict(TABS)[name]
                if name == "setup":
                    ok = all(o for n, o in items if n != "เป้าหมาย")
                elif name == "goal":
                    ok = self.goal_ready()
                else:
                    ok = True
                lb.config(text=base + ("  ✓" if ok and name != "pace" else ""))
        except tk.TclError:
            pass

    def set_tile(self, key, value, fmt, empty="ยังไม่ได้ตั้ง"):
        P = self.P
        lb = self.tile_val.get(key)
        if lb is None:
            return
        try:
            lb.config(text=fmt(value) if value else empty, fg=P["ok"] if value else P["muted"])
        except tk.TclError:
            pass

    def describe(self, key):
        """สรุปเงื่อนไขเป็นประโยค อ่านจากค่าที่ตั้งไว้ปัจจุบัน"""
        c = self.cfg[key]
        cm = lambda x: "≥" if x == ">=" else "="
        if key == "ancient":
            s = f"หยุดเมื่อ ผลรวม % ของ {c['total_slots']} ช่อง {cm(c['cmp'])} {c['target_sum']}  (ค่าต่อช่องที่ยอมรับ {c['row_min']}–{c['row_max']})"
            return s + (f" · แต่ละช่องอย่างน้อย {c['min_each']}" if str(c.get("min_each", "")).strip() else "")
        if key == "weapon":
            return f"หยุดเมื่อ ผลรวม {c['stat_name']} ในทุกแถว {cm(c['cmp'])} {c['target_sum']}  (ค่าต่อแถวที่เป็นไปได้: {c['valid_values']})"

        def one(t):
            kw = t["keywords"].strip() or "(อะไรก็ได้)"
            v = t["value"].strip()
            mx = str(t.get("max", "")).strip()
            if t["cmp"] == ">=" and (v or mx):
                tail = f" ค่า {v or '…'}–{mx}" if mx else f" ค่า ≥ {v}"
            elif v:
                tail = f" ค่า = {v}"
            else:
                tail = ""
            return f"“{kw}”{tail}"
        if key in JADE_LIKE:
            rows = [f"แถว {i + 1}: {one(t)}" for i, t in enumerate(c["targets"]) if jade_active(t)]
            head = "หยุดเมื่อฝั่งซ้ายหรือขวาฝั่งใดฝั่งหนึ่งตรงครบทุกแถวนี้ → " if key == "lunahat" else "หยุดเมื่อตรงครบทุกแถวนี้พร้อมกัน → "
            return (head + " · ".join(rows)) if rows else "ยังไม่ได้เปิดแถวใดเลย — เปิดสวิตช์อย่างน้อย 1 แถว"
        act = [t for t in c["targets"] if (jade_active(t) if key == "clothing" else t["on"])]
        parts = []
        if act:
            goal = {"any": "เจอข้อใดข้อหนึ่ง", "two": "เจออย่างน้อย 2 ข้อ", "all": "เจอครบทุกข้อ"}.get(c.get("goal"), "")
            parts.append(f"ค้นหาช่อง {c['search_slots']} · หยุดเมื่อ{goal} → " + " · ".join(one(t) for t in act))
        if key == "clothing" and c.get("sum_on"):
            comb = "และ" if c.get("combine") == "all" else "หรือ"
            parts.append(("  " + comb + "  " if parts else "") + f"ผลรวม {cm(c.get('sum_cmp'))} {c.get('sum_target')}" +
                         (f" (นับเฉพาะ “{c['sum_kw']}”)" if str(c.get("sum_kw", "")).strip() else ""))
        return "".join(parts) if parts else "ยังไม่ได้เปิดเป้าหมายใดเลย — เปิดสวิตช์อย่างน้อย 1 แถว"

    def ui_tick(self):
        """ทุก 0.5 วิ: ตรวจค่าที่กรอก (เงียบ ๆ) อัปเดตสรุปเงื่อนไข ความพร้อม และเวลา"""
        try:
            if not self.running:
                ok = self.collect_profile(self.key, silent=True)
                v = self.pv.get(self.key, {})
                if "summary" in v:
                    v["summary"].config(text=self.describe(self.key) if ok else "⚠ มีช่องที่กรอกไม่ถูกต้อง (ต้องเป็นตัวเลข / ค่าต่ำสุดต้องไม่เกินค่าสูงสุด)",
                                        fg=self.P["text"] if ok else self.P["bad"])
                self.refresh_all()
            if self.t0:
                end = self.t_end or time.time()
                el = max(0.01, end - self.t0)
                self.stat["time"].config(text="%d:%02d" % divmod(int(el), 60))
                self.stat["rate"].config(text="%.0f" % (self.n_resets * 60.0 / el) if self.n_resets else "–")
        except tk.TclError:
            pass
        except Exception:
            log_error("ui_tick")
        self.after(500, self.ui_tick)

    def tick_anim(self):
        self.anim_idx += 1
        for lb, frames in self.anim:
            try:
                lb.config(image=frames[self.anim_idx % len(frames)])
            except tk.TclError:
                pass
        self.after(self.anim_delay, self.tick_anim)

    def ring_tick(self):
        try:
            self.ring.spin()
        except Exception:
            pass
        self.after(45, self.ring_tick)

    def on_wheel(self, e):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except Exception:
            return
        while w is not None:
            s = getattr(w, "_scroll", None)
            if s is not None:
                s.wheel(e)
                return
            if isinstance(w, tk.Text):
                return
            w = getattr(w, "master", None)

    # ------------------------------------------------------------ บันทึก / สถานะ / แจ้งเตือน
    def log(self, msg):
        self.msgs.put(("log", msg))

    def status(self, msg):
        self.msgs.put(("status", msg))

    def write_log(self, msg):
        try:
            self.txt.configure(state="normal")
            self.txt.insert("end", msg + "\n", log_tag(msg))
            n = int(self.txt.index("end-1c").split(".")[0])
            if n > 600:
                self.txt.delete("1.0", f"{n - 500}.0")
            self.txt.see("end")
            self.txt.configure(state="disabled")
        except tk.TclError:
            pass

    def clear_log(self):
        self.log_lines.clear()
        try:
            self.txt.configure(state="normal")
            self.txt.delete("1.0", "end")
            self.txt.configure(state="disabled")
        except tk.TclError:
            pass

    def set_status(self, text):
        P = self.P
        if "✅" in text:
            kind = "ok"
        elif "⚠" in text or "ผิดพลาด" in text or "ฉุกเฉิน" in text:
            kind = "bad"
        elif "หยุด" in text:
            kind = "warn"
        elif "Reset แล้ว" in text or "เริ่มใน" in text or "..." in text:
            kind = "info"
        else:
            kind = None
        try:
            self.pill.config(text=text, bg=P[kind + "_bg"] if kind else P["surface2"], fg=P[kind] if kind else P["muted"])
        except tk.TclError:
            pass

    def banner(self, text, kind="info", actions=(), persist=False):
        P = self.P
        try:
            f = tk.Frame(self.banner_host, bg=P[kind + "_bg"])
            f.pack(fill="x", padx=28, pady=(0, 8))
            tk.Label(f, text=text, font=self.fnt(10, True), bg=P[kind + "_bg"], fg=P[kind], justify="left", anchor="w",
                     wraplength=px(620)).pack(side="left", padx=12, pady=8, fill="x", expand=True)
            x = tk.Label(f, text="✕", font=self.fnt(10, True), bg=P[kind + "_bg"], fg=P[kind], cursor="hand2", padx=10)
            x.pack(side="right")
            x.bind("<Button-1>", lambda e: f.destroy())
            for label, cmd in actions:
                self.btn(f, label, cmd, "primary", h=30, size=9).pack(side="right", padx=4, pady=6)
            if not persist:
                self.after(16000, lambda: f.destroy() if f.winfo_exists() else None)
            return f
        except tk.TclError:
            return None

    def set_running(self, on):
        self.running = on
        try:
            self.btn_start.set_enabled(not on)
            self.btn_stop.set_enabled(on)
            self.ring.set(mode="run" if on else self.ring.mode if self.ring.mode in ("ok", "warn") else "idle")
        except tk.TclError:
            pass

    def apply_discord(self):
        """สวิตช์ Discord ถูกกด: ใช้ค่าทันทีและจำไว้ในไฟล์ตั้งค่า"""
        try:
            com = self.cfg["common"]
            com["discord_on"] = bool(self.dc_on_var.get())
            com["discord_detail"] = bool(self.dc_detail_var.get())
            discord.configure(com["discord_on"], com["discord_detail"])
            self.dc_lbl.config(text=discord.status_text())
            self.save_settings()
        except Exception:
            pass

    def dc_refresh(self):
        """อัปเดตข้อความสถานะการเชื่อมต่อ Discord ทุก 2 วินาที (หยุดเองเมื่อหน้านี้ถูกสร้างใหม่)"""
        try:
            lbl = self.dc_lbl
            if not lbl.winfo_exists():
                return
            lbl.config(text=discord.status_text())
            self.after(2000, self.dc_refresh)
        except Exception:
            pass

    def alert(self):
        threading.Thread(target=play_alert, args=(self.sound_var.get(), self.vol_var.get()), daemon=True).start()

    def test_sound(self):
        threading.Thread(target=play_alert, args=(True, self.vol_var.get()), daemon=True).start()

    def open_folder(self):
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            os.startfile(DATA_DIR)
        except Exception:
            pass

    # ------------------------------------------------------------ รับข้อความจากเธรดทำงาน
    def poll(self):
        try:
            while True:
                kind, payload = self.msgs.get_nowait()
                try:
                    self.handle(kind, payload)
                except Exception:
                    log_error("handle:" + str(kind))
        except queue.Empty:
            pass
        self.after(100, self.poll)

    def handle(self, kind, payload):
        P = self.P
        if kind == "log":
            self.log_lines.append(payload)
            self.write_log(payload)
        elif kind == "status":
            self.set_status(payload)
        elif kind == "found":
            self._found = payload      # เก็บไว้ก่อน แล้วโชว์ popup ตอนได้รับ "done" (หลังดึงหน้าต่างหลักขึ้นมาแล้ว)
        elif kind == "problems_final":
            self._problems = payload   # เก็บไว้ก่อน แล้วโชว์ popup ตอนได้รับ "done"
        elif kind == "problems":
            self.show_problems(*payload)
        elif kind == "started":
            self._found = None
            self._problems = None
            self.t0, self.t_end = time.time(), None
            self.n_resets, self.best, self.last, self.goal = 0, None, None, None
            self.hist.clear()
            self.ring.set(num="0", cap="รอบ Reset", mode="run", frac=None)
            self.spark.set([])
            for k in ("best", "last", "rate"):
                self.stat[k].config(text="–")
        elif kind == "tick":
            d = payload
            self.n_resets, self.best, self.last, self.goal = d["i"], d["best"], d["last"], d["goal"]
            discord.progress(d["i"], d["best"], d["goal"], d["summed"])
            self.hist.append(d["last"])
            summed = d["summed"]
            fm = (lambda x: fmt_num(x)) if summed else (lambda x: f"{int(x)}/{int(d['goal'])}")
            self.stat["best"].config(text=fm(d["best"]))
            self.stat["last"].config(text=fm(d["last"]))
            self.ring.set(num=str(d["i"]), cap="รอบ Reset", frac=(d["best"] / d["goal"]) if d["goal"] else None)
            self.spark.set(list(self.hist), d["goal"])
        elif kind == "count":
            self.n_resets = payload
            self.ring.set(num=str(payload))
        elif kind == "admin":
            self.offer_admin()
        elif kind == "done":
            self.t_end = time.time()
            ok = bool(payload and payload.startswith("ได้ค่าที่ต้องการแล้ว"))
            discord.set(self.key, "found" if ok else "stopped")   # (เดิมเช็กแค่คำว่า "ได้ค่า" ทำให้ข้อความ "ยังไม่ได้ค่าที่ต้องการ" ถูกนับเป็นสำเร็จ)
            self.ring.mode = "ok" if ok else ("warn" if payload else "idle")
            self.set_running(False)
            self.ring.draw()
            if payload:
                try:
                    self.deiconify()
                    self.lift()
                    self.attributes("-topmost", True)
                    self.after(800, lambda: self.attributes("-topmost", False))
                except tk.TclError:
                    pass
                self.banner(("✅  " if ok else "⚠  ") + payload.split("\n")[0], "ok" if ok else "warn", persist=ok)
                if ok:
                    found, self._found = getattr(self, "_found", None), None
                    if found:
                        self.after(250, lambda: self.show_found_popup(found))
                else:
                    pr, self._problems = getattr(self, "_problems", None), None
                    if pr:
                        self.after(250, lambda: self.show_problems(*pr))
                    else:
                        messagebox.showwarning(APP_NAME, payload, parent=self)
        elif kind == "update":
            info, manual = payload
            if info:
                self.banner(f"มีเวอร์ชันใหม่ v{info['version']}" + (f" — {info.get('notes')}" if info.get("notes") else ""), "info",
                            actions=[("อัปเดตเลย", lambda: self.do_update(info))], persist=True)
            elif manual:
                self.banner("คุณใช้เวอร์ชันล่าสุดแล้ว", "ok")
        elif kind == "update_err":
            if payload[1]:
                self.banner("ตรวจหาอัปเดตไม่สำเร็จ: " + payload[0], "bad")
        elif kind == "downloaded":
            apply_update(payload)
            self.on_close()

    # ------------------------------------------------------------ อัปเดต
    def check_update(self, manual=False):
        if not UPDATE_URL:
            if manual:
                self.banner("ยังไม่ได้ตั้งค่าลิงก์อัปเดต (UPDATE_URL)", "warn")
            return

        def work():
            try:
                self.msgs.put(("update", (fetch_update_info(), manual)))
            except Exception as e:
                self.msgs.put(("update_err", (str(e), manual)))
        threading.Thread(target=work, daemon=True).start()

    def do_update(self, info):
        if not getattr(sys, "frozen", False):
            messagebox.showinfo(APP_NAME, "การอัปเดตอัตโนมัติใช้ได้เฉพาะตอนเปิดจากไฟล์ .exe", parent=self)
            return
        self.banner("กำลังดาวน์โหลดเวอร์ชันใหม่ ... ห้ามปิดโปรแกรม", "info")

        def work():
            try:
                self.msgs.put(("downloaded", download_update(info)))
            except Exception as e:
                self.msgs.put(("update_err", ("ดาวน์โหลดไม่สำเร็จ: %s" % e, True)))
        threading.Thread(target=work, daemon=True).start()

    # ------------------------------------------------------------ สลับโหมด / ธีม / ปิดโปรแกรม
    def switch_mode(self, key):
        if key == self.key:
            return
        if self.running:
            self.banner("กำลังทำงานอยู่ กดหยุดก่อนแล้วค่อยสลับโหมด", "warn")
            return
        self.collect_profile(self.key, silent=True)
        self.save_settings()
        self.key = key
        self.cfg["profile"] = key
        discord.set(key, "idle")
        self.refresh_all()
        self.show_tab(self.tab)
        self.save_settings()

    def back_to_launcher(self):
        """กลับไปหน้า Launcher เพื่อเปลี่ยนโหมด (ปิดหน้าหลักแล้วเปิดใหม่ผ่าน --launcher)"""
        if self.running:
            self.banner("กำลังทำงานอยู่ กดหยุดก่อนแล้วค่อยกลับไปเปลี่ยนโหมด", "warn")
            return
        try:
            self.collect_all_silent()
            self.save_settings()
            restart_app("--launcher")
        except Exception as e:
            messagebox.showerror(APP_NAME, f"กลับไปหน้า Launcher ไม่ได้: {e}", parent=self)
            return
        self.on_close()

    def set_theme(self, name):
        if name not in PALETTES or name == self.theme:
            return
        if self.running:
            self.banner("กดหยุดก่อนแล้วค่อยเปลี่ยนธีม", "warn")
            self.after(20, lambda: self.theme_var.set(self.theme))
            return
        self.collect_all_silent()
        self.save_settings()
        save_theme(name)
        self.theme, self.P = name, PALETTES[name]
        self.after(10, self.build)

    def save_settings(self):
        try:
            self.cfg["profile"] = self.key
            if not store_set("settings", json.dumps(self.cfg, ensure_ascii=False)):
                raise OSError("เขียน Registry ไม่ได้")
        except Exception as e:
            self.log(f"บันทึกค่าไม่ได้: {e}")

    def on_close(self):
        self.stop_evt.set()
        discord.close()
        try:
            self.collect_all_silent()
            self.save_settings()
        except Exception:
            pass
        try:
            self.destroy()
        except Exception:
            pass

    # ------------------------------------------------------------ ปรับตำแหน่ง (ชี้เมาส์)
    def pick_tesseract(self):
        p = filedialog.askopenfilename(title="เลือก tesseract.exe", filetypes=[("tesseract", "tesseract.exe"), ("all", "*.*")])
        if p:
            self.cfg["common"]["tesseract_path"] = p
            pytesseract.pytesseract.tesseract_cmd = p
            self.tess_ok = find_tesseract(p)
            self.refresh_all()
            self.save_settings()

    def pick_window(self):
        if not HAS_WIN32:
            messagebox.showerror(APP_NAME, "ต้องติดตั้ง pywin32 ก่อน (pip install pywin32)", parent=self)
            return

        def done(p):
            h = win32gui.WindowFromPoint(p)
            if not h:
                self.lbl_win.config(text="เลือกไม่สำเร็จ", fg=self.P["bad"])
                return
            self.hwnd = h
            root = win32gui.GetAncestor(h, 2)
            title = win32gui.GetWindowText(root) or win32gui.GetClassName(root)
            self.lbl_win.config(text=f"✓ {title[:40]}", fg=self.P["ok"])
            self.refresh_all()
        self.capture("ชี้เมาส์ที่ตัวเกม (ตรงไหนก็ได้ในหน้าต่างเกม)", done)

    def hud_show(self, text):
        try:
            if self.hud is None or not self.hud.winfo_exists():
                self.hud = tk.Toplevel(self)
                self.hud.overrideredirect(True)
                self.hud.attributes("-topmost", True)
                self.hud_lbl = tk.Label(self.hud, font=self.fnt(16, True), bg=self.P["rail"], fg=self.P["accent"], padx=26, pady=14, justify="center")
                self.hud_lbl.pack()
            self.hud_lbl.config(text=text)
            self.hud.update_idletasks()
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            w, h = self.hud.winfo_reqwidth(), self.hud.winfo_reqheight()
            self.hud.geometry(f"+{(sw - w) // 2}+{sh - h - 130}")
        except Exception:
            pass

    def hud_hide(self):
        try:
            if self.hud is not None:
                self.hud.destroy()
        except Exception:
            pass
        self.hud = None

    def capture(self, text, callback, seconds=4):
        if self.capturing:
            return
        self.capturing = True

        def tick(n):
            if n > 0:
                self.hud_show(f"{text}\n⏱  {n}")
                self.set_status(f"{text} ... ({n})")
                self.after(1000, lambda: tick(n - 1))
            else:
                p = pyautogui.position()
                self.hud_hide()
                self.capturing = False
                self.set_status(f"บันทึก {p.x}, {p.y} แล้ว")
                try:
                    callback((p.x, p.y))
                except Exception:
                    log_error("capture")
        tick(seconds)

    def offer_admin(self):
        if is_admin():
            messagebox.showwarning(APP_NAME, "BeeHappy รันแบบ Administrator อยู่แล้ว แต่ยังส่งคลิกเข้าเกมไม่ได้ (Access is denied)\n"
                                             "ลองสลับไปใช้ 'หน้าจอจริง' แทน", parent=self)
            return
        if messagebox.askyesno(APP_NAME, "ส่งคลิกเข้าเกมไม่ได้ (Access is denied)\n\n"
                                         "เกมน่าจะรันด้วยสิทธิ์ Administrator แต่ BeeHappy ยังไม่ได้รันแบบ Administrator\n"
                                         "รีสตาร์ท BeeHappy เป็น Administrator ตอนนี้เลยไหม?\n\n"
                                         "(ค่าที่ตั้งไว้จะถูกบันทึกให้ แล้วต้องกด 'เลือกหน้าต่างเกม' ใหม่อีกครั้ง)", parent=self):
            self.restart_as_admin()

    def restart_as_admin(self):
        try:
            self.collect_all_silent()
            self.save_settings()
            if getattr(sys, "frozen", False):
                exe, params = sys.executable, ""
            else:
                exe, params = sys.executable, f'"{os.path.abspath(__file__)}"'
            r = ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, APP_DIR, 1)
            if r > 32:
                self.on_close()
            else:
                messagebox.showwarning(APP_NAME, "รีสตาร์ทเป็น Administrator ไม่สำเร็จ (อาจกดยกเลิกในหน้าต่าง UAC)\n"
                                                 "ลองคลิกขวาที่โปรแกรม แล้วเลือก 'Run as administrator' เอง", parent=self)
        except Exception as e:
            messagebox.showerror(APP_NAME, f"รีสตาร์ทไม่ได้: {e}", parent=self)

    def win_origin(self):
        try:
            if HAS_WIN32 and self.hwnd and win32gui.IsWindow(self.hwnd):
                return win32gui.ClientToScreen(self.hwnd, (0, 0))
        except Exception:
            pass
        return None

    def rel_of(self, p):
        o = self.win_origin()
        return [p[0] - o[0], p[1] - o[1]] if o else None

    def cal_btn(self):
        key = self.key

        def done(p):
            self.cfg[key]["btn"] = list(p)
            self.cfg[key]["btn_rel"] = self.rel_of(p)
            self.refresh_all()
            self.save_settings()
        self.capture("ชี้ที่ปุ่ม Reset", done)

    def cal_confirm(self):
        key = self.key

        def done(p):
            self.cfg[key]["confirm"] = list(p)
            self.cfg[key]["confirm_rel"] = self.rel_of(p)
            self.refresh_all()
            self.save_settings()
        self.capture("ชี้ที่ปุ่มยืนยัน", done)

    def clear_confirm(self):
        self.pc["confirm"] = None
        self.pc["confirm_rel"] = None
        self.refresh_all()
        self.save_settings()

    def cal_region(self):
        key = self.key

        def second(tl):
            def done(br):
                reg = {"left": min(tl[0], br[0]), "top": min(tl[1], br[1]),
                       "width": max(10, abs(br[0] - tl[0])), "height": max(10, abs(br[1] - tl[1]))}
                self.cfg[key]["region"] = reg
                o = self.win_origin()
                self.cfg[key]["region_rel"] = ({**reg, "left": reg["left"] - o[0], "top": reg["top"] - o[1]} if o else None)
                self.refresh_all()
                self.save_settings()
            self.after(300, lambda: self.capture("ชี้มุมขวาล่างของกรอบ", done))
        self.capture("ชี้มุมซ้ายบนของกรอบ", second)

    def cal_point(self, name, text):
        """ตั้งจุดคลิกเพิ่มเติมของ Luna Hat (จุดเลือกฝั่งซ้าย/ขวา, ปุ่ม Select) เก็บทั้งพิกัดจอและพิกัดเทียบหน้าต่างเกม"""
        key = self.key

        def done(p):
            self.cfg[key][name] = list(p)
            self.cfg[key][name + "_rel"] = self.rel_of(p)
            self.refresh_all()
            self.save_settings()
        self.capture(text, done)

    def cal_region_l(self):
        key = self.key

        def second(tl):
            def done(br):
                reg = {"left": min(tl[0], br[0]), "top": min(tl[1], br[1]),
                       "width": max(10, abs(br[0] - tl[0])), "height": max(10, abs(br[1] - tl[1]))}
                self.cfg[key]["region_l"] = reg
                o = self.win_origin()
                self.cfg[key]["region_l_rel"] = ({**reg, "left": reg["left"] - o[0], "top": reg["top"] - o[1]} if o else None)
                self.refresh_all()
                self.save_settings()
            self.after(300, lambda: self.capture("ชี้มุมขวาล่างของกรอบฝั่งซ้าย", done))
        self.capture("ชี้มุมซ้ายบนของกรอบฝั่งซ้าย (Pre-changes)", second)

    # ------------------------------------------------------------ ความเร็ว (FPS)
    def apply_fps_preset(self, name):
        vals = SPEED_PRESETS.get(name)
        if not vals:
            return
        self._fps_busy = True
        try:
            for k, x in zip(SPEED_KEYS, vals):
                self.speed_vars[k].set("%g" % x)
        finally:
            self._fps_busy = False
        self.log("ℹ ตั้งความเร็วตาม %s: กดค้าง %g วิ · ภาพนิ่ง %g วิ · รออย่างน้อย %g วิ · รอนานสุด %g วิ" % ((name,) + tuple(vals)))

    def apply_fps_by_monitor(self):
        hz = self._hz or monitor_hz()
        if not hz:
            messagebox.showinfo(APP_NAME, "อ่านความถี่จอไม่ได้ ให้เลือกตาม FPS เกมจากรายการแทน", parent=self)
            return
        name = min(SPEED_PRESETS, key=lambda n: abs(int(n.split()[0]) - hz))
        self.fps_var.set(name)
        self.apply_fps_preset(name)

    def sync_fps_label(self, *_a):
        if self._fps_busy:
            return
        try:
            cur = tuple(float(self.speed_vars[k].get()) for k in SPEED_KEYS)
        except (ValueError, tk.TclError):
            cur = None
        name = next((n for n, vals in SPEED_PRESETS.items() if cur and all(abs(a - b) < 1e-9 for a, b in zip(cur, vals))), SPEED_CUSTOM)
        if self.fps_var.get() != name:
            self.fps_var.set(name)

    def weapon_pick_stat(self, name):
        """Weapon: สลับสเตตัสที่นับ จำค่าของอันเดิมไว้ แล้วโหลดค่าของอันใหม่"""
        v, pc = self.pv.get("weapon", {}), self.cfg["weapon"]
        if "stat_name" not in v or name not in WEAPON_STATS:
            return
        old = v.get("cur") or v["stat_name"].get()
        if old == name:
            return
        ps = pc.setdefault("per_stat", {})
        ps[old] = {"target_sum": v["sum"].get().strip(), "cmp": v["cmp"].get(), "valid_values": v["valid_values"].get().strip()}
        new = ps.get(name) or weapon_stat_defaults(name)
        v["cur"] = name
        v["sum"].set(new["target_sum"])
        v["cmp"].set(new["cmp"] if new["cmp"] in ("=", ">=") else ">=")
        v["valid_values"].set(new["valid_values"])
        self.log(f"ℹ Weapon: เปลี่ยนไปนับ {name} (ผลรวม {new['cmp']} {new['target_sum']} · ค่าต่อแถว {new['valid_values']})")

    # ------------------------------------------------------------ อ่านค่าจากฟอร์มลง cfg
    def collect_profile(self, key, silent=False):
        def fail(title, why, fix):
            if not silent:
                self.show_tab("goal")
                self.show_problems([make_problem(title, why, fix, tab="goal")])
            return False

        v = self.pv.get(key)
        if not v:
            return False
        raw_total = str(v["total"].get()).strip()
        try:
            total = int(raw_total)
            if not 1 <= total <= 6:
                raise ValueError
        except ValueError:
            return fail("'จำนวนช่องทั้งหมดในกรอบ' ไม่ถูกต้อง",
                        f"ต้องเป็นเลขจำนวนเต็ม 1 ถึง 6 แต่พิมพ์ว่า “{raw_total}”",
                        ["แท็บ ② → ช่อง 'จำนวนช่องทั้งหมดในกรอบ' ใส่จำนวนช่อง/แถวที่เกมแสดงจริง (เช่น Rune และ Clothing = 3, Jade Luna = 6)"])
        if key in ("rune", "clothing"):
            try:
                parse_slots(v["slots"].get(), total)
            except ValueError as e:
                return fail("'ช่องที่ค้นหา' ไม่ถูกต้อง", str(e),
                            ["แท็บ ② → ช่อง 'ช่องที่ค้นหา' พิมพ์เลขช่องที่ต้องการให้ตรวจ คั่นด้วยจุลภาค เช่น 2,3",
                             f"เลขต้องอยู่ระหว่าง 1 ถึง {total} (จำนวนช่องทั้งหมดที่ตั้งไว้)"])
        pc = self.cfg[key]
        if key == "weapon":
            try:
                float(v["sum"].get())
                vv = [x for x in re.split(r"[,\s]+", v["valid_values"].get().strip()) if x]
                if not vv:
                    raise ValueError
                [float(x) for x in vv]
            except ValueError:
                return fail("ผลรวม หรือ 'ค่าที่เป็นไปได้ต่อแถว' ไม่ใช่ตัวเลข",
                            f"ผลรวมที่พิมพ์: “{v['sum'].get()}”  ·  ค่าที่เป็นไปได้ต่อแถวที่พิมพ์: “{v['valid_values'].get()}”",
                            ["แท็บ ② → 'ผลรวมที่ต้องการ' ใส่ตัวเลขอย่างเดียว",
                             "'ค่าที่เป็นไปได้ต่อแถว' ใส่ตัวเลขคั่นด้วยจุลภาค เช่น 100,150,200,250,300 หรือ 3,4,5,6,8 (ห้ามเว้นว่าง)"])
            pc.update({"total_slots": total, "stat_name": v["stat_name"].get().strip(), "target_sum": v["sum"].get().strip(),
                       "cmp": v["cmp"].get(), "valid_values": ",".join(vv)})
            pc.setdefault("per_stat", {})[pc["stat_name"]] = {"target_sum": pc["target_sum"], "cmp": pc["cmp"], "valid_values": pc["valid_values"]}
            return True
        if key == "ancient":
            try:
                float(v["sum"].get())
                me = v["min_each"].get().strip()
                if me:
                    float(me)
                lo, hi = float(v["row_min"].get()), float(v["row_max"].get())
                if lo > hi:
                    raise ValueError
            except ValueError:
                return fail("ผลรวม / ขั้นต่ำต่อช่อง / ช่วงค่าที่ยอมรับ ใช้ไม่ได้",
                            f"ผลรวม “{v['sum'].get()}” · ขั้นต่ำต่อช่อง “{v['min_each'].get()}” · ช่วงค่าที่ยอมรับ “{v['row_min'].get()}” ถึง “{v['row_max'].get()}”",
                            ["แท็บ ② → ทุกช่องข้างต้นต้องเป็นตัวเลข (ขั้นต่ำต่อช่องเว้นว่างได้)",
                             "'ช่วงค่าที่ยอมรับ' ค่าต่ำสุดต้องไม่มากกว่าค่าสูงสุด"])
            pc.update({"total_slots": total, "target_sum": v["sum"].get().strip(), "cmp": v["cmp"].get(), "min_each": me,
                       "row_min": v["row_min"].get().strip(), "row_max": v["row_max"].get().strip()})
            return True
        targets = []
        for idx, (on, kw, cmp_, val) in enumerate(v["rows"]):
            s = val.get().strip()
            code = "=" if key in JADE_LIKE else cmp_.get()
            mx_s = v["maxes"][idx].get().strip() if key == "clothing" else ""
            for label_, x in (("ค่า", s), ("ถึง", mx_s)):
                if x:
                    try:
                        float(x)
                    except ValueError:
                        return fail(f"แถว {idx + 1}: ช่อง '{label_}' ไม่ใช่ตัวเลข", f"พิมพ์ว่า “{x}” ซึ่งแปลงเป็นตัวเลขไม่ได้",
                                    ["พิมพ์เฉพาะตัวเลข ทศนิยมได้ เช่น 0.23 (ไม่ต้องใส่ % หรือ + และใช้จุดเป็นทศนิยม ไม่ใช้จุลภาค)"])
            if code != ">=":
                mx_s = ""
            if s and mx_s and float(s) > float(mx_s):
                return fail(f"แถว {idx + 1}: ค่าต่ำสุดมากกว่าค่าสูงสุด", f"ค่า {s} มากกว่า 'ถึง' {mx_s} จึงไม่มีค่าไหนผ่านเลย",
                            ["แท็บ ② → สลับค่าสองช่องนี้ให้ค่าต่ำสุดน้อยกว่าหรือเท่ากับค่าสูงสุด"])
            targets.append({"on": bool(on.get()), "keywords": kw.get().strip(), "cmp": code, "value": s, "max": mx_s})
        if key == "clothing":
            st = v["sum_target"].get().strip()
            try:
                float(st)
            except ValueError:
                return fail("'ผลรวมที่ต้องการ' ไม่ใช่ตัวเลข", f"พิมพ์ว่า “{st}” ซึ่งแปลงเป็นตัวเลขไม่ได้",
                            ["แท็บ ② → ช่อง 'ผลรวมที่ต้องการ' ใส่ตัวเลขอย่างเดียว เช่น 200 (แม้ไม่ได้เปิดผลรวม ช่องนี้ก็ต้องเป็นตัวเลข)"])
            pc.update({"sum_on": bool(v["sum_on"].get()), "sum_target": st, "sum_cmp": v["sum_cmp"].get(),
                       "sum_kw": v["sum_kw"].get().strip(), "combine": v["combine"].get()})
        pc["total_slots"], pc["targets"] = total, targets
        if key == "lunahat" and "on_fail" in v:
            pc["on_fail"] = v["on_fail"].get()
        if key in ("rune", "clothing"):
            pc["search_slots"] = v["slots"].get().strip()
            pc["goal"] = v["goal"].get()
        return True

    def collect_common(self, silent=False):
        com = self.cfg["common"]
        for key, var in self.speed_vars.items():
            raw = str(var.get()).strip()
            try:
                com[key] = int(float(raw)) if key == "max_resets" else float(raw)
            except ValueError:
                if not silent:
                    self.show_tab("pace")
                    self.show_problems([make_problem(
                        f"ช่อง '{SPEED_LABELS.get(key, key)}' ไม่ใช่ตัวเลข", f"พิมพ์ว่า “{raw}” ซึ่งแปลงเป็นตัวเลขไม่ได้",
                        ["แท็บ ③ → แก้ช่องนี้ให้เป็นตัวเลข เช่น 0.5 (ใช้จุดเป็นทศนิยม ไม่ใช้จุลภาค)"], tab="pace")])
                return False
        com.update({"mode": self.mode_var.get(), "on_unreadable": self.unread_var.get(), "show_raw": bool(self.raw_var.get()),
                    "sound_on": bool(self.sound_var.get()), "volume": int(self.vol_var.get()),
                    "discord_on": bool(self.dc_on_var.get()), "discord_detail": bool(self.dc_detail_var.get())})
        return True

    def collect(self, silent=False):
        return self.collect_profile(self.key, silent) and self.collect_common(silent)

    def collect_all_silent(self):
        for k in PROFILE_ORDER:
            self.collect_profile(k, silent=True)
        self.collect_common(silent=True)

    # ------------------------------------------------------------ เตรียมรัน / ทดสอบ
    def screen_rect(self):
        """ขอบเขตหน้าจอรวมทุกจอ (left, top, width, height) ใช้เช็กว่าตำแหน่งที่ตั้งไว้ยังอยู่ในจอ ไม่ได้ = None"""
        try:
            s = mss.MSS() if hasattr(mss, "MSS") else mss.mss()
            try:
                m = s.monitors[0]
                return (m["left"], m["top"], m["width"], m["height"])
            finally:
                s.close()
        except Exception:
            return None

    def prepare(self, full=False):
        """ตรวจความพร้อม + สร้างค่าที่ใช้รัน ถ้ายังรันไม่ได้จะเด้ง popup บอก 'ทุกปัญหาที่เจอ' พร้อมวิธีแก้ แล้วคืน None
        full=True (ตอนกดเริ่ม) ตรวจเป้าหมายและความเร็วด้วย · False (ทดสอบอ่านค่า/คลิก) ตรวจเฉพาะการเชื่อมกับเกม"""
        c = self.pc
        com = self.cfg["common"]
        mode = com.get("mode", "screen")
        probs = []
        if not c["btn"]:
            probs.append(make_problem("ยังไม่ได้ตั้งตำแหน่งปุ่ม Reset", "โปรแกรมยังไม่รู้ว่าต้องคลิกตรงไหนในเกม",
                                      ["แท็บ ① → การ์ด 'ปุ่ม Reset' กด 'ชี้ตำแหน่ง' แล้วเอาเมาส์ไปคลิกที่ปุ่ม Reset ในเกม"], tab="setup"))
        if not c["region"]:
            probs.append(make_problem("ยังไม่ได้ตั้งกรอบอ่านค่า", "โปรแกรมยังไม่รู้ว่าต้องอ่านข้อความจากส่วนไหนของหน้าจอ",
                                      ["แท็บ ① → การ์ด 'กรอบอ่านค่า' กด 'ตั้งกรอบ (2 จุด)' แล้วคลิกมุมซ้ายบนและมุมขวาล่าง ให้ครอบทุกแถวข้อความในเกม"], tab="setup"))
        if not find_tesseract(com.get("tesseract_path", "")):
            probs.append(make_problem(
                "ไม่พบ Tesseract OCR", "โปรแกรมต้องใช้ Tesseract อ่านตัวอักษรจากภาพ แต่หาไฟล์ tesseract.exe ไม่เจอในเครื่อง",
                ["แท็บ ① → กด 'เลือกไฟล์ tesseract.exe' แล้วชี้ไปที่ไฟล์ (ปกติอยู่ที่ C:\\Program Files\\Tesseract-OCR)",
                 "ถ้ายังไม่ได้ติดตั้ง: ติดตั้ง Tesseract OCR ก่อน แล้วเปิดโปรแกรมใหม่"], tab="setup"))
        if mode == "window":
            if not HAS_WIN32:
                probs.append(make_problem("โหมดหลังวินโดว์ใช้ไม่ได้ เพราะไม่มีไลบรารี pywin32",
                                          "โหมดนี้ต้องใช้ pywin32 ในการจับภาพและส่งคลิกเข้าหน้าต่างเกม แต่ติดตั้งไม่สำเร็จหรือไม่ได้รวมมากับโปรแกรม",
                                          ["แท็บ ① → เปลี่ยน 'โหมดการทำงาน' เป็น 'หน้าจอจริง'", "หรือติดตั้ง pywin32 (pip install pywin32) แล้วเปิดโปรแกรมใหม่"], tab="setup"))
            elif not self.hwnd:
                probs.append(make_problem("ยังไม่ได้เลือกหน้าต่างเกม", "โหมดหลังวินโดว์ต้องรู้ว่าจะจับภาพและส่งคลิกเข้าหน้าต่างไหน",
                                          ["แท็บ ① → กด 'เลือกหน้าต่างเกม' แล้วคลิกที่หน้าต่างเกม"], tab="setup"))
            elif not self.window_ok():
                probs.append(make_problem("หน้าต่างเกมที่เลือกไว้ปิดไปแล้ว", "หน้าต่างที่เคยเลือกไม่อยู่แล้ว (เกมถูกปิดหรือเปิดใหม่ จะได้หน้าต่างใหม่)",
                                          ["เปิดเกมให้พร้อม แล้วแท็บ ① → กด 'เลือกหน้าต่างเกม' ใหม่"], tab="setup"))
            else:
                try:
                    if win32gui.IsIconic(self.hwnd):
                        probs.append(make_problem("หน้าต่างเกมถูกย่อ", "โหมดหลังวินโดว์จับภาพจากหน้าต่างเกมโดยตรง ถ้าหน้าต่างถูกย่อ จะไม่มีภาพให้อ่าน",
                                                  ["คืนขนาดหน้าต่างเกมให้เห็นปกติ (เปิดโปรแกรมอื่นทับได้ แต่ห้ามกดย่อ)"], tab="setup"))
                except Exception:
                    pass
        if self.key == "lunahat":      # Luna Hat: ต้องมีกรอบฝั่งซ้าย (อ่านเสมอ) · จุดเลือกฝั่งกับปุ่ม Select (ตอนกดเริ่ม)
            if not c.get("region_l"):
                probs.append(make_problem("ยังไม่ได้ตั้งกรอบฝั่งซ้าย (Pre-changes)", "โปรแกรมต้องอ่านค่าฝั่งซ้ายเพื่อเทียบกับฝั่งขวา",
                                          ["แท็บ ① → การ์ด 'กรอบฝั่งซ้าย · Pre' กด 'ตั้งกรอบ (2 จุด)' ครอบทุกแถวฝั่งซ้าย"], tab="setup"))
            if full:
                need = [("pick_r", "จุดเลือกฝั่งขวา"), ("select", "ปุ่ม Select")]
                if c.get("on_fail", "left") in ("left", "better"):
                    need.insert(0, ("pick_l", "จุดเลือกฝั่งซ้าย"))
                for k_, nm in need:
                    if not c.get(k_):
                        probs.append(make_problem(f"ยังไม่ได้ตั้งตำแหน่ง {nm}", "โปรแกรมต้องคลิกเลือกฝั่งแล้วกด Select แทนคุณ จึงต้องรู้ตำแหน่งนี้",
                                                  [f"แท็บ ① → การ์ด '{nm}' กด 'ชี้ตำแหน่ง' แล้วเอาเมาส์ไปวางที่ตำแหน่งนั้นในเกม"], tab="setup"))
        setup_ok = not probs

        run = json.loads(json.dumps({**com, **c}))
        run["profile"] = self.key
        if self.key in JADE_LIKE:
            run["slots"] = [i + 1 for i, t in enumerate(c["targets"]) if jade_active(t)]
        elif self.key in SUM_PROFILES:
            run["slots"] = list(range(1, c["total_slots"] + 1))
        else:
            run["slots"] = parse_slots(c["search_slots"], c["total_slots"])
        run["hwnd"] = None
        if full:
            probs += check_goal(run) + check_speed(run)
        if setup_ok:
            client = None
            if mode == "window":
                run["hwnd"] = self.hwnd
                try:
                    win32gui.PostMessage(self.hwnd, 0, 0, 0)
                except Exception as e:
                    if is_access_denied(e):
                        self.offer_admin()
                        return None
                ox, oy = win32gui.ClientToScreen(self.hwnd, (0, 0))
                run["btn"] = list(c["btn_rel"]) if c.get("btn_rel") else [c["btn"][0] - ox, c["btn"][1] - oy]
                if c["confirm"]:
                    run["confirm"] = list(c["confirm_rel"]) if c.get("confirm_rel") else [c["confirm"][0] - ox, c["confirm"][1] - oy]
                run["region"] = dict(c["region_rel"]) if c.get("region_rel") else {
                    "left": c["region"]["left"] - ox, "top": c["region"]["top"] - oy,
                    "width": c["region"]["width"], "height": c["region"]["height"]}
                if self.key == "lunahat":
                    for k_ in ("pick_l", "pick_r", "select"):
                        if c.get(k_):
                            run[k_] = list(c[k_ + "_rel"]) if c.get(k_ + "_rel") else [c[k_][0] - ox, c[k_][1] - oy]
                    if c.get("region_l"):
                        rl = c["region_l"]
                        run["region_l"] = dict(c["region_l_rel"]) if c.get("region_l_rel") else {
                            "left": rl["left"] - ox, "top": rl["top"] - oy, "width": rl["width"], "height": rl["height"]}
                try:
                    l_, t_, r_, b_ = win32gui.GetClientRect(self.hwnd)
                    client = (r_ - l_, b_ - t_)
                except Exception:
                    client = None
            probs += check_geometry(run, self.screen_rect() if mode == "screen" else None, client)

        errors = [p for p in probs if p["sev"] == "error"]
        warns = [p for p in probs if p["sev"] != "error"]
        if errors:
            first = next((p["tab"] for p in errors if p["tab"]), None)
            if first:
                self.show_tab(first)
            self.show_problems(errors + warns)
            return None
        for w in warns:
            self.log(f"⚠ {w['title']} — {w['why']}")
        if warns:
            self.banner("⚠  " + warns[0]["title"] + (f"  (และอีก {len(warns) - 1} เรื่องที่ควรตรวจ ดูในบันทึก)" if len(warns) > 1 else ""), "warn")
        return run

    def save_debug(self, img, name="debug_capture.png"):
        try:
            ok, buf = cv2.imencode(".png", img)
            if ok:
                path = data_path(name)
                with open(path, "wb") as f:
                    f.write(buf.tobytes())
                return path
        except Exception:
            pass
        return None

    def show_problems(self, problems, context=""):
        """popup แจ้งปัญหา: พลาดที่ขั้นตอนไหน · เกิดจากอะไร · ต้องแก้อย่างไร (มีปุ่มพาไปแท็บที่ต้องแก้) ไม่บล็อกโปรแกรม"""
        P = self.P
        probs = [p for p in problems if p]
        if not probs:
            return
        for p in probs:
            try:
                self.log(f"⚠ [{step_label(p['tab'])}] {p['title']} — {p['why']}")
            except Exception:
                pass
        try:
            old = getattr(self, "problem_win", None)
            if old is not None:
                try:
                    old.destroy()
                except Exception:
                    pass
            n_err = sum(1 for p in probs if p["sev"] == "error")
            col = "bad" if n_err else "warn"
            win = tk.Toplevel(self)
            self.problem_win = win
            win.title(f"{APP_NAME} · ตรวจพบปัญหา" if n_err else f"{APP_NAME} · ควรตรวจสอบ")
            win.configure(bg=P["bg"])
            win.resizable(False, False)
            try:
                win.attributes("-topmost", True)
            except tk.TclError:
                pass
            wrap = px(510)
            foot = tk.Frame(win, bg=P["bg"])
            foot.pack(side="bottom", fill="x")
            sc = Scroll(win, P)
            sc.pack(side="top", fill="both", expand=True)
            body = sc.body

            head = tk.Frame(body, bg=P[col + "_bg"])
            head.pack(fill="x", padx=22, pady=(20, 12))
            tk.Label(head, text="⚠  โปรแกรมยังทำงานไม่ได้" if n_err else "⚠  ควรตรวจสอบก่อน", font=self.fnt(17, True),
                     bg=P[col + "_bg"], fg=P[col], anchor="w").pack(fill="x", padx=18, pady=(14, 2))
            sub = f"พบ {len(probs)} เรื่อง" + (f"  ·  {context}" if context else "")
            tk.Label(head, text=sub, font=self.fnt(10), bg=P[col + "_bg"], fg=P[col], anchor="w", justify="left",
                     wraplength=wrap).pack(fill="x", padx=18, pady=(0, 14))

            def go(tab):
                try:
                    win.destroy()
                except Exception:
                    pass
                try:
                    self.show_tab(tab)
                    self.deiconify()
                    self.lift()
                except tk.TclError:
                    pass

            for n, p in enumerate(probs, 1):
                c2 = "bad" if p["sev"] == "error" else "warn"
                outer = tk.Frame(body, bg=P["line"])
                outer.pack(fill="x", padx=22, pady=(0, 12))
                card = tk.Frame(outer, bg=P["surface"])
                card.pack(fill="both", expand=True, padx=1, pady=1)
                inner = tk.Frame(card, bg=P["surface"])
                inner.pack(fill="x", padx=18, pady=14)
                top = tk.Frame(inner, bg=P["surface"])
                top.pack(fill="x")
                tk.Label(top, text=str(n), font=self.fnt(10, True), bg=P[c2 + "_bg"], fg=P[c2], width=3, pady=2).pack(side="left", padx=(0, 10))
                tk.Label(top, text="พลาดที่: " + step_label(p["tab"]), font=self.fnt(9, True), bg=P["surface2"], fg=P["muted"],
                         padx=8, pady=3).pack(side="left")
                if p["sev"] != "error":
                    tk.Label(top, text="ควรตรวจ", font=self.fnt(9, True), bg=P["warn_bg"], fg=P["warn"], padx=8, pady=3).pack(side="left", padx=(8, 0))
                self.lbl(inner, p["title"], 12, True, bg=P["surface"], anchor="w", justify="left", wraplength=wrap).pack(fill="x", pady=(10, 0))
                self.lbl(inner, "เกิดจากอะไร", 9, True, muted=True, bg=P["surface"], anchor="w").pack(fill="x", pady=(10, 0))
                self.lbl(inner, p["why"], 10, bg=P["surface"], anchor="w", justify="left", wraplength=wrap).pack(fill="x")
                if p["fix"]:
                    self.lbl(inner, "วิธีแก้", 9, True, muted=True, bg=P["surface"], anchor="w").pack(fill="x", pady=(10, 0))
                    for k, s in enumerate(p["fix"], 1):
                        self.lbl(inner, f"{k}.  {s}", 10, bg=P["surface"], anchor="w", justify="left", wraplength=wrap).pack(fill="x", pady=(2, 0))
                if p["detail"]:
                    box = tk.Frame(inner, bg=P["logbg"])
                    box.pack(fill="x", pady=(10, 0))
                    tk.Label(box, text=p["detail"], font=(self.mono, 9), bg=P["logbg"], fg=P["logfg"], justify="left", anchor="w",
                             wraplength=wrap - px(20), padx=10, pady=8).pack(fill="x")
                if p["tab"]:
                    self.btn(inner, "ไปที่ " + step_label(p["tab"]), lambda t=p["tab"]: go(t), "soft", h=32, size=9).pack(anchor="w", pady=(12, 0))

            btns = tk.Frame(foot, bg=P["bg"])
            btns.pack(pady=14)

            def do_copy():
                try:
                    self.clipboard_clear()
                    self.clipboard_append(problems_text(probs, context))
                    self.update()
                    copy_btn.set_text("คัดลอกแล้ว ✓")
                except tk.TclError:
                    pass

            copy_btn = self.btn(btns, "คัดลอกรายละเอียด", do_copy, "ghost", h=42, size=10)
            copy_btn.pack(side="left", padx=6)
            self.btn(btns, "ตกลง", win.destroy, "primary", w=150, h=42, size=11).pack(side="left", padx=6)

            win.update_idletasks()
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            ww = min(px(640), sw - 40)
            hh = min(body.winfo_reqheight() + foot.winfo_reqheight() + 4, sh - px(120))
            win.geometry(f"{ww}x{hh}+{max(0, (sw - ww) // 2)}+{max(0, (sh - hh) // 3)}")
            win.after(80, lambda: dark_titlebar(win, P["dark"]))
            win.lift()
            win.focus_force()
        except Exception:
            log_error("show_problems")
            try:
                messagebox.showwarning(APP_NAME, problems_text(probs, context), parent=self)
            except Exception:
                pass

    def show_found_popup(self, info):
        """popup แจ้งเตือนตอนสุ่มได้ค่าที่ต้องการ พร้อมอธิบายผลตามโหมด (ไม่บล็อกโปรแกรม ปิดด้วยปุ่ม 'ตกลง')"""
        P = self.P
        try:
            old = getattr(self, "found_win", None)
            if old is not None:
                try:
                    old.destroy()
                except Exception:
                    pass
            win = tk.Toplevel(self)
            self.found_win = win
            win.title(f"{APP_NAME} · ได้ค่าที่ต้องการแล้ว")
            win.configure(bg=P["bg"])
            win.resizable(False, False)
            try:
                win.attributes("-topmost", True)
            except tk.TclError:
                pass
            wrap = px(470)
            foot = tk.Frame(win, bg=P["bg"])
            foot.pack(side="bottom", fill="x")
            sc = Scroll(win, P)
            sc.pack(side="top", fill="both", expand=True)
            body = sc.body

            # หัว: ผลสำเร็จ + จำนวนรอบ/เวลา
            el = int((self.t_end or time.time()) - self.t0) if self.t0 else 0
            head = tk.Frame(body, bg=P["ok_bg"])
            head.pack(fill="x", padx=22, pady=(20, 12))
            tk.Label(head, text="✅  ได้ค่าที่ต้องการแล้ว!", font=self.fnt(17, True), bg=P["ok_bg"], fg=P["ok"],
                     anchor="w").pack(fill="x", padx=18, pady=(14, 2))
            tk.Label(head, text=f"{info['icon']} {info['mode']}  ·  Reset {info['resets']} ครั้ง  ·  ใช้เวลา %d:%02d" % divmod(el, 60),
                     font=self.fnt(10), bg=P["ok_bg"], fg=P["ok"], anchor="w").pack(fill="x", padx=18, pady=(0, 14))

            # ตัวการ์ด: สรุป + เหตุผลที่หยุด + รายการที่ตรวจ
            outer = tk.Frame(body, bg=P["line"])
            outer.pack(fill="x", padx=22, pady=(0, 12))
            card = tk.Frame(outer, bg=P["surface"])
            card.pack(fill="both", expand=True, padx=1, pady=1)
            inner = tk.Frame(card, bg=P["surface"])
            inner.pack(fill="x", padx=18, pady=14)
            self.lbl(inner, info["headline"], 12, True, bg=P["surface"], anchor="w", justify="left",
                     wraplength=wrap + px(40)).pack(fill="x")
            self.lbl(inner, info["why"], 9, muted=True, bg=P["surface"], anchor="w", justify="left",
                     wraplength=wrap + px(40)).pack(fill="x", pady=(4, 0))
            if info["items"]:
                self.sep(inner)
            for it in info["items"]:
                ok = it["ok"]
                row = tk.Frame(inner, bg=P["surface"])
                row.pack(fill="x", pady=5)
                tk.Label(row, text="✓" if ok else "–", font=self.fnt(11, True), bg=P["ok_bg"] if ok else P["surface2"],
                         fg=P["ok"] if ok else P["muted"], width=3, pady=2).pack(side="left", anchor="n", padx=(0, 12))
                col = tk.Frame(row, bg=P["surface"])
                col.pack(side="left", fill="x", expand=True)
                self.lbl(col, it["title"], 10, True, bg=P["surface"], anchor="w").pack(fill="x")
                if it["want"]:
                    self.lbl(col, "ต้องการ:  " + it["want"], 9, muted=True, bg=P["surface"], anchor="w", justify="left",
                             wraplength=wrap).pack(fill="x")
                if it["got"]:
                    self.lbl(col, "ได้:  " + it["got"], 10, color=P["ok"] if ok else P["text"], bg=P["surface"], anchor="w",
                             justify="left", wraplength=wrap).pack(fill="x")
                if it["raw"] and it["raw"] != it["got"]:
                    self.lbl(col, "ข้อความที่อ่านได้:  " + it["raw"], 8, muted=True, bg=P["surface"], anchor="w",
                             justify="left", wraplength=wrap).pack(fill="x")

            # ข้อความทุกช่องที่อ่านได้ในรอบที่ผ่าน
            if info["all"]:
                self.lbl(body, "ค่าที่อ่านได้ทั้งหมดในรอบที่ผ่าน", 9, True, muted=True, anchor="w").pack(fill="x", padx=22, pady=(2, 4))
                logbox = tk.Frame(body, bg=P["logbg"])
                logbox.pack(fill="x", padx=22, pady=(0, 16))
                tk.Label(logbox, text="\n".join(info["all"]), font=(self.mono, 9), bg=P["logbg"], fg=P["logfg"], justify="left",
                         anchor="w", wraplength=wrap + px(40), padx=12, pady=10).pack(fill="x")

            self.btn(foot, "ตกลง", win.destroy, "primary", w=150, h=42, size=11).pack(pady=14)

            # ขนาด/ตำแหน่ง: กึ่งกลางจอ สูงตามเนื้อหา (ไม่เกินความสูงจอ ถ้าเกินจะเลื่อนได้)
            win.update_idletasks()
            sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
            ww = min(px(600), sw - 40)
            hh = min(body.winfo_reqheight() + foot.winfo_reqheight() + 4, sh - px(120))
            win.geometry(f"{ww}x{hh}+{max(0, (sw - ww) // 2)}+{max(0, (sh - hh) // 3)}")
            win.after(80, lambda: dark_titlebar(win, P["dark"]))
            win.lift()
            win.focus_force()
        except Exception:
            log_error("show_found_popup")

    def show_preview(self, img):
        P = self.P
        try:
            old = getattr(self, "preview_win", None)
            if old is not None:
                try:
                    old.destroy()
                except Exception:
                    pass
            im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            sc = max(1, min(3, 560 // max(im.width, 1)))
            im = im.resize((im.width * sc, im.height * sc), LANCZOS)
            win = tk.Toplevel(self)
            self.preview_win = win
            win.title("ภาพที่โปรแกรมเห็น")
            win.configure(bg=P["bg"])
            tk.Label(win, text="นี่คือสิ่งที่ BeeHappy เห็นในกรอบ ควรเห็นรายการสเตตัสครบทุกแถวและอ่านชัด\n"
                               "ถ้าเป็นภาพอื่น/เลื่อนไปจากเดิม แปลว่ากรอบผิดที่ (หน้าต่างเกมอาจถูกย้าย) ให้ตั้งกรอบใหม่",
                     bg=P["bg"], fg=P["muted"], font=self.fnt(9), justify="left").pack(padx=16, pady=(14, 6))
            tkimg = ImageTk.PhotoImage(im, master=win)
            lb = tk.Label(win, image=tkimg, bg=P["logbg"], bd=0)
            lb.image = tkimg
            lb.pack(padx=16, pady=6)
            self.btn(win, "ปิด", win.destroy, "primary", h=34).pack(pady=(6, 14))
            win.after(80, lambda: dark_titlebar(win, P["dark"]))
        except Exception:
            log_error("show_preview")

    def test_read(self):
        if not self.collect():
            return
        run = self.prepare()
        if not run:
            return
        g = None
        try:
            g = Grabber(run["mode"], run["hwnd"])
            img = g.grab(run["region"])
            entries = read_entries(img)
            if run["profile"] not in SUM_PROFILES:
                rows = read_rows(img, run["total_slots"])
                if rows is not None:
                    entries = rows
            if run["profile"] == "ancient":
                res = ancient_read(img, run)
                if res:
                    entries = res[1]
            elif run["profile"] == "weapon":
                res = weapon_read(img, run)
                if res:
                    entries = res[1]
        except Exception as e:
            log_error("test_read")
            self.show_problems([exception_problem(e, run)], "ขณะทดสอบอ่านค่า")
            return
        finally:
            if g:
                g.close()
        path = self.save_debug(img)
        self.show_preview(img)
        self.log(f"--- ทดสอบอ่านค่า ({PROFILES[self.key]['name']}) ---")
        if run["mode"] == "window" and float(img.mean()) < 2:
            self.log("⚠ ภาพที่จับได้เป็นสีดำ เกมนี้น่าจะจับภาพหลังวินโดว์ไม่ได้ ให้ใช้โหมดหน้าจอจริงแทน")
        if path:
            self.log(f"บันทึกภาพที่จับได้ที่: {path}")
        self.log(f"อ่านได้ {sum(1 for e in entries if str(e).strip())} รายการ (ตั้งไว้ {run['total_slots']})")
        for i, t in enumerate(entries, 1):
            self.log(f"  ช่อง {i}: {t if str(t).strip() else '(อ่านไม่ได้)'}")
        if run["profile"] == "weapon":
            self.log(f"  สเตตัสที่นับ: {run['stat_name']} (ค่าที่เป็นไปได้ต่อแถว: {run['valid_values']})")
            for i, t in enumerate(entries, 1):
                val = weapon_row_value(t, run)
                self.log(f"  แถว {i} นับเป็น: " + ("อ่านตัวเลขไม่ชัด" if val is None else fmt_num(val)))
            done, m = evaluate(entries, run)
            if m:
                self.log("=> " + " + ".join(fmt_num(x) for x in m["vals"]) + f" = {fmt_num(m['sum'])} (เป้า {run['cmp']} {run['target_sum']})")
            else:
                self.log("⚠ อ่านค่าไม่ครบ หรืออ่านตัวเลขของสเตตัสที่นับไม่ชัด ตรวจกรอบแล้วลองใหม่")
            self.log("=> ตรงเงื่อนไขแล้ว" if done else "=> ยังไม่ตรงเงื่อนไข")
        elif run["profile"] == "ancient":
            done, m = evaluate(entries, run)
            if m:
                self.log("=> ค่าแต่ละช่อง: " + " + ".join(fmt_num(x) for x in m["vals"]) + f" = {fmt_num(m['sum'])} (เป้า {run['cmp']} {run['target_sum']})")
            else:
                self.log("⚠ อ่านค่า % ไม่ครบ หรืออยู่นอกช่วงที่ยอมรับ ตรวจกรอบแล้วลองใหม่")
            self.log("=> ตรงเงื่อนไขแล้ว" if done else "=> ยังไม่ตรงเงื่อนไข")
        elif any(t["on"] for t in run["targets"]) or (run["profile"] == "clothing" and run.get("sum_on")):
            done, m = evaluate(entries, run)
            if "sum" in m:
                self.log("=> ผลรวม: " + (" + ".join(fmt_num(x) for x in m["vals"]) or "0") + f" = {fmt_num(m['sum'])} (เป้า {run['sum_cmp']} {run['sum_target']})")
            self.log("=> ตรงเงื่อนไขแล้ว" if done else "=> ยังไม่ตรงเงื่อนไข")
        if run["profile"] == "lunahat":
            self.log("   ↑ ฝั่งขวา (Post-changes) · ด้านล่างคือฝั่งซ้าย (Pre-changes)")
            g2 = None
            try:
                g2 = Grabber(run["mode"], run["hwnd"])
                img_l = g2.grab(run["region_l"])
                ent_l = read_rows(img_l, run["total_slots"])
                if ent_l is None:
                    ent_l = read_entries(img_l)
                p2 = self.save_debug(img_l, "debug_capture_left.png")
                if p2:
                    self.log(f"บันทึกภาพฝั่งซ้ายที่: {p2}")
                self.log(f"ฝั่งซ้ายอ่านได้ {sum(1 for e in ent_l if str(e).strip())} รายการ (ตั้งไว้ {run['total_slots']})")
                for i, t in enumerate(ent_l, 1):
                    self.log(f"  ซ้าย ช่อง {i}: {t if str(t).strip() else '(อ่านไม่ได้)'}")
                if any(t["on"] for t in run["targets"]):
                    done_l, _m = evaluate(ent_l, run)
                    self.log("=> ฝั่งซ้าย ตรงเงื่อนไขแล้ว" if done_l else "=> ฝั่งซ้าย ยังไม่ตรงเงื่อนไข")
                probs_l = diagnose_capture(img_l, run, ent_l)
                if probs_l:
                    self.show_problems(probs_l, "ผลจากการทดสอบอ่านค่าฝั่งซ้าย")
            except Exception as e:
                log_error("test_read_left")
                self.show_problems([exception_problem(e, run)], "ขณะทดสอบอ่านค่าฝั่งซ้าย")
            finally:
                if g2:
                    g2.close()
        probs = diagnose_capture(img, run, entries)
        if probs:
            self.show_problems(probs, "ผลจากการทดสอบอ่านค่า")

    def test_click(self):
        if not self.collect():
            return
        run = self.prepare()
        if not run:
            return
        self.log("จะคลิก Reset 1 ครั้งใน 3 วินาที... (ระวัง: เสียค่า Reset จริง)")

        def go():
            try:
                do_click(run["mode"], run["hwnd"], run["btn"], run["click_hold"])
                if run["confirm"]:
                    time.sleep(0.3)
                    do_click(run["mode"], run["hwnd"], run["confirm"], run["click_hold"])
                self.log("คลิกแล้ว ดูในเกมว่ามีการ Reset จริงไหม")
            except Exception as e:
                self.log(f"คลิกไม่สำเร็จ: {e}")
                if is_access_denied(e):
                    self.msgs.put(("admin", None))
                else:
                    self.msgs.put(("problems", ([exception_problem(e, run)], "ขณะทดสอบคลิก")))
        self.after(3000, lambda: threading.Thread(target=go, daemon=True).start())

    # ------------------------------------------------------------ เริ่ม / หยุด / วนสุ่ม
    def start(self):
        if self.running:
            return
        if not self.collect():
            return
        run = self.prepare(full=True)      # ตรวจเป้าหมาย/ความเร็ว/การเชื่อมกับเกม ถ้าผิดจะเด้ง popup บอกทุกปัญหาที่เจอ
        if not run:
            return
        if self.key in SUM_PROFILES:
            run["goal_n"] = float(run["target_sum"])
        elif self.key in JADE_LIKE:
            run["goal_n"] = float(len(run["slots"]))
        else:
            act = [t for t in run["targets"] if (jade_active(t) if self.key == "clothing" else t["on"])]
            g = run.get("goal")
            run["goal_n"] = float(len(act) if g == "all" else 2 if g == "two" else 1) if act else None
        self.collect_all_silent()
        self.save_settings()
        self.stop_evt.clear()
        self.clear_banners()
        discord.set(self.key, "running", target=discord_target_text(run))
        self.ring.mode = "run"
        self.set_running(True)
        threading.Thread(target=self.run_loop_hat if self.key == "lunahat" else self.run_loop, args=(run,), daemon=True).start()

    def clear_banners(self):
        try:
            for w in self.banner_host.winfo_children():
                w.destroy()
        except tk.TclError:
            pass

    def stop(self):
        self.stop_evt.set()
        self.status("กำลังหยุด...")

    def run_loop(self, cfg):
        final_msg = None
        grabber = None
        mode, hwnd = cfg["mode"], cfg["hwnd"]
        total = cfg["total_slots"]
        ancient = cfg["profile"] == "ancient"
        weapon = cfg["profile"] == "weapon"
        summed = ancient or weapon
        best = None
        best_score = None
        problems, ctx = [], ""          # ปัญหาที่จะแจ้งเป็น popup ตอนจบ
        no_change = unread = 0          # จำนวนรอบติดกันที่ 'คลิกแล้วภาพไม่เปลี่ยน' / 'อ่านค่าไม่ครบ'
        last_entries = []
        try:
            for n in (5, 4, 3, 2, 1):
                if self.stop_evt.is_set():
                    raise StopIteration
                tip = "คลิกที่หน้าต่างเกม 1 ครั้ง" if mode == "screen" else "เตรียมพร้อม"
                self.status(f"เริ่มใน {n} วินาที... {tip}")
                time.sleep(1)
            self.msgs.put(("started", None))
            self.log("⚙ ความเร็วที่ใช้จริง: กดค้าง %g วิ · รอให้ภาพนิ่ง %g วิ · รออย่างน้อย %g วิ · รอนานสุด %g วิ"
                     % (cfg["click_hold"], cfg["settle"], cfg["min_wait"], cfg["max_wait"]))
            grabber = Grabber(mode, hwnd)
            rect = cfg["region"]
            for i in range(1, cfg["max_resets"] + 1):
                if self.stop_evt.is_set():
                    break
                t_a = time.perf_counter()
                before = grabber.grab(rect)
                if i == 1:      # เช็กภาพก่อนคลิกครั้งแรก: ถ้าดำ/ว่างเปล่า อ่านอะไรไม่ได้อยู่แล้ว หยุดก่อนจะเสียค่า Reset
                    pre = diagnose_image(before, mode)
                    if pre:
                        self.log("⚠ ภาพในกรอบอ่านค่าผิดปกติ จึงหยุดก่อนคลิก Reset (ยังไม่เสียค่า Reset)")
                        self.status("⚠ ภาพในกรอบอ่านค่าผิดปกติ หยุดก่อนเริ่ม")
                        self.alert()
                        problems, ctx = pre, "หยุดก่อนคลิก Reset ครั้งแรก (ยังไม่เสียค่า Reset)"
                        final_msg = "หยุดก่อนเริ่ม: ภาพในกรอบอ่านค่าผิดปกติ"
                        break
                do_click(mode, hwnd, cfg["btn"], cfg["click_hold"])
                if cfg["confirm"]:
                    time.sleep(pace(cfg, 0.15, 0.5))
                    do_click(mode, hwnd, cfg["confirm"], cfg["click_hold"])
                changed = wait_for_result(grabber, rect, before, cfg, self.stop_evt)
                if not self.stop_evt.is_set():
                    if changed is None:     # ขนาดภาพจากกรอบเปลี่ยนกลางคัน = หน้าต่างเกมถูกย่อ/ขยาย
                        self.log("⚠ ขนาดภาพจากกรอบอ่านค่าเปลี่ยนไประหว่างสุ่ม")
                        self.status("⚠ ขนาดหน้าต่างเกมเปลี่ยน หยุดไว้ก่อน")
                        self.alert()
                        problems = [make_problem(
                            "ขนาดภาพในกรอบอ่านค่าเปลี่ยนไประหว่างสุ่ม",
                            "หน้าต่างเกมถูกย่อ/ขยาย/เปลี่ยนความละเอียดกลางคัน กรอบอ่านค่าจึงตัดภาพได้ไม่เหมือนเดิม",
                            ["อย่าปรับขนาดหรือย่อหน้าต่างเกมระหว่างสุ่ม", "แท็บ ① → ตั้งปุ่ม/กรอบอ่านค่าใหม่ แล้วกดเริ่มใหม่"], tab="setup")]
                        ctx = f"หยุดที่ Reset ครั้งที่ {i}"
                        final_msg = "ขนาดหน้าต่างเกมเปลี่ยนระหว่างสุ่ม จึงหยุดไว้ก่อน"
                        break
                    if changed:
                        no_change = 0
                    else:       # คลิกแล้วภาพในกรอบไม่ขยับเลยตลอดเวลาที่รอ
                        no_change += 1
                        self.log(f"⚠ [{i}] คลิก Reset แล้วภาพในกรอบไม่เปลี่ยน (ติดกัน {no_change} ครั้ง)")
                        if no_change >= 3:
                            self.status("⚠ คลิกแล้วภาพไม่เปลี่ยน หยุดไว้ก่อน")
                            self.alert()
                            problems = [click_no_effect_problem(cfg, no_change)]
                            ctx = f"หยุดที่ Reset ครั้งที่ {i} เพื่อไม่ให้เสียค่า Reset เปล่าๆ"
                            final_msg = "คลิก Reset แล้วภาพไม่เปลี่ยนติดกัน 3 ครั้ง จึงหยุดไว้ก่อน"
                            break
                t_b = time.perf_counter()

                entries, ok_read, last_img = [], False, None
                for _ in range(6 if summed else 3):
                    if self.stop_evt.is_set():
                        break
                    last_img = grabber.grab(rect)
                    if ancient:
                        res = ancient_read(last_img, cfg)
                        if res:
                            entries, ok_read = res[1], True
                            break
                        entries = read_entries(last_img)
                        time.sleep(pace(cfg, 0.4, 0.5))
                    elif weapon:
                        res = weapon_read(last_img, cfg)
                        if res:
                            entries, ok_read = res[1], True
                            break
                        entries = read_entries(last_img)
                        time.sleep(pace(cfg, 0.4, 0.5))
                    else:
                        rows = read_rows(last_img, total)
                        entries = rows if rows is not None else read_entries(last_img)
                        if len(entries) == total and all(str(entries[s_ - 1]).strip() for s_ in cfg["slots"] if s_ <= total):
                            ok_read = True
                            break
                        time.sleep(pace(cfg, 0.3, 0.5))
                t_c = time.perf_counter()
                last_entries = entries
                tm = f"  ⏱ รอผล {t_b - t_a:.2f}s · อ่านค่า {t_c - t_b:.2f}s"
                if self.stop_evt.is_set() and not ok_read:
                    break

                if not ok_read:
                    self.msgs.put(("count", i))
                    if last_img is not None:
                        path = self.save_debug(last_img, "debug_fail.png")
                        if path:
                            self.log(f"บันทึกภาพที่อ่านไม่ได้ไว้ที่: {path}")
                    self.log(f"[{i}] อ่านค่าไม่ครบ ได้ {sum(1 for e in entries if str(e).strip())} รายการ (ต้องเป็น {total}): {entries}")
                    unread += 1
                    if cfg["on_unreadable"] == "stop" or unread >= 10:
                        self.status("⚠ อ่านค่าไม่ครบ หยุดไว้ก่อน")
                        self.alert()
                        problems = unreadable_problems(cfg, last_img, entries)
                        ctx = f"หยุดที่ Reset ครั้งที่ {i}" + ("" if cfg["on_unreadable"] == "stop" else
                              f" (อ่านค่าไม่ได้ติดกัน {unread} ครั้ง จึงหยุดแม้ตั้งไว้ว่า 'ข้ามแล้วสุ่มต่อ' เพื่อไม่ให้เสีย Reset เปล่าๆ)")
                        final_msg = "อ่านค่าจากหน้าจอได้ไม่ครบจำนวนช่อง จึงหยุดไว้เพื่อไม่ให้สุ่มทับผลที่อาจดี"
                        break
                    continue
                unread = 0

                done, matches = evaluate(entries, cfg)
                if summed:
                    score = float(matches["sum"])
                else:
                    hits = [k for k, x in matches.items() if k not in ("sum", "vals") and isinstance(x, list) and x]
                    score = float(len(hits)) if cfg.get("goal_n") else float(matches.get("sum", 0))
                best_score = score if best_score is None else max(best_score, score)
                self.msgs.put(("tick", {"i": i, "best": best_score, "last": score, "goal": cfg.get("goal_n"), "summed": summed or not cfg.get("goal_n")}))
                if summed:
                    best = matches["sum"] if best is None else max(best, matches["sum"])
                    self.status(f"Reset แล้ว {i} ครั้ง · ผลรวมสูงสุดที่เคยได้ {fmt_num(best)}")
                    shown = (" + ".join(fmt_num(x) for x in matches["vals"]) +
                             f" = {fmt_num(matches['sum'])}  (เป้า {cfg['cmp']} {cfg['target_sum']})")
                else:
                    self.status(f"Reset แล้ว {i} ครั้ง")
                    shown = " | ".join(f"ช่อง{s}: {entries[s - 1]}" for s in cfg["slots"])
                    if "sum" in matches:
                        best = matches["sum"] if best is None else max(best, matches["sum"])
                        self.status(f"Reset แล้ว {i} ครั้ง · ผลรวมสูงสุดที่เคยได้ {fmt_num(best)}")
                        shown += f"  ‖ ผลรวม = {fmt_num(matches['sum'])} (เป้า {cfg['sum_cmp']} {cfg['sum_target']})"
                self.log((f"[{i}] {'✓' if done else '✗'} {shown}" if cfg["show_raw"] else f"[{i}] {'✓' if done else '✗'}") + tm)

                if done:
                    self.log(f"\n✅ ได้ค่าที่ต้องการแล้ว! (Reset {i} ครั้ง)")
                    for s in cfg["slots"]:
                        self.log(f"   ช่อง {s}: {entries[s - 1]}")
                    if summed or "sum" in matches:
                        self.log(f"   ผลรวม = {fmt_num(matches['sum'])}")
                    self.status(f"✅ สำเร็จ! Reset {i} ครั้ง")
                    try:    # เตรียมคำอธิบายผลสำหรับ popup (ถ้าพลาดก็ไม่กระทบการหยุด/เสียงเตือน)
                        self.msgs.put(("found", explain_result(cfg, entries, matches, i)))
                    except Exception:
                        log_error("explain_result")
                    self.alert()
                    final_msg = f"ได้ค่าที่ต้องการแล้ว! (Reset {i} ครั้ง)"
                    break
            else:
                self.status("ครบจำนวนครั้งสูงสุดแล้ว")
                final_msg = "ครบจำนวนครั้งสูงสุดแล้ว แต่ยังไม่ได้ค่าที่ต้องการ"
                problems = [max_reached_problem(cfg, cfg["max_resets"], last_entries, best_score)]
                ctx = "โปรแกรมทำงานปกติ แต่ยังไม่เจอค่าที่ตรงเงื่อนไข"
        except StopIteration:
            pass
        except pyautogui.FailSafeException as e:
            self.log("หยุดฉุกเฉิน (เมาส์ชนมุมซ้ายบนสุด)")
            self.status("หยุดฉุกเฉิน")
            problems = [exception_problem(e, cfg)]
            final_msg = "หยุดฉุกเฉิน: เมาส์ชนมุมซ้ายบนสุดของจอ"
        except Exception as e:
            if is_access_denied(e):
                self.log("⚠ ส่งคลิกเข้าเกมไม่ได้ (Access is denied): เกมรันด้วยสิทธิ์ Administrator แต่ BeeHappy ไม่ใช่")
                self.status("⚠ ต้องรัน BeeHappy แบบ Administrator")
                self.msgs.put(("admin", None))
            else:
                log_error("run_loop")
                self.log(f"เกิดข้อผิดพลาด: {e}")
                self.status("เกิดข้อผิดพลาด")
                problems = [exception_problem(e, cfg)]
                final_msg = "หยุดเพราะเกิดข้อผิดพลาด"
                self.alert()
        finally:
            if grabber:
                grabber.close()
            if self.stop_evt.is_set() and not final_msg:
                self.status("หยุดแล้ว")
            if problems:
                self.msgs.put(("problems_final", (problems, ctx)))
            self.msgs.put(("done", final_msg))

    # ------------------------------------------------------------ Luna Hat: Reset -> อ่านซ้าย/ขวา -> เลือกฝั่ง -> Select
    def read_side(self, grabber, rect, cfg, tries=3):
        """อ่านข้อความ 1 ฝั่ง (ครบทุกช่อง) คืน (entries, อ่านครบไหม, ภาพล่าสุด)"""
        total, entries, img = cfg["total_slots"], [], None
        for _ in range(tries):
            if self.stop_evt.is_set():
                break
            img = grabber.grab(rect)
            rows = read_rows(img, total)
            entries = rows if rows is not None else read_entries(img)
            if len(entries) == total and all(str(entries[s_ - 1]).strip() for s_ in cfg["slots"] if s_ <= total):
                return entries, True, img
            time.sleep(pace(cfg, 0.3, 0.5))
        return entries, False, img

    @staticmethod
    def hat_score(matches):
        """จำนวนแถวที่ตรงเงื่อนไขในฝั่งนั้น"""
        return float(sum(1 for x in matches.values() if isinstance(x, list) and x))

    def hat_choose(self, cfg, side):
        """คลิกเลือกฝั่ง (L/R) แล้วกด Select แล้วรอให้เกมอัปเดต"""
        do_click(cfg["mode"], cfg["hwnd"], cfg["pick_l" if side == "L" else "pick_r"], cfg["click_hold"])
        time.sleep(pace(cfg, 0.25, 0.5))
        do_click(cfg["mode"], cfg["hwnd"], cfg["select"], cfg["click_hold"])
        time.sleep(max(cfg["min_wait"], cfg["settle"]))

    def run_loop_hat(self, cfg):
        final_msg = None
        grabber = None
        mode, hwnd = cfg["mode"], cfg["hwnd"]
        best_score = None
        problems, ctx = [], ""
        no_change = unread = 0
        last_entries = []
        goal_n = cfg.get("goal_n")
        on_fail = cfg.get("on_fail", "left")
        SIDE = {"L": "ฝั่งซ้าย (Pre-changes)", "R": "ฝั่งขวา (Post-changes)"}
        show = lambda ent: " | ".join(f"ช่อง{s_}: {ent[s_ - 1]}" for s_ in cfg["slots"] if s_ <= len(ent))
        try:
            for n in (5, 4, 3, 2, 1):
                if self.stop_evt.is_set():
                    raise StopIteration
                tip = "คลิกที่หน้าต่างเกม 1 ครั้ง" if mode == "screen" else "เตรียมพร้อม"
                self.status(f"เริ่มใน {n} วินาที... {tip}")
                time.sleep(1)
            self.msgs.put(("started", None))
            self.log("⚙ ความเร็วที่ใช้จริง: กดค้าง %g วิ · รอให้ภาพนิ่ง %g วิ · รออย่างน้อย %g วิ · รอนานสุด %g วิ"
                     % (cfg["click_hold"], cfg["settle"], cfg["min_wait"], cfg["max_wait"]))
            self.log("🎩 Luna Hat · ไม่ตรงเป้าหมาย → " + dict(HAT_FAIL_LABELS).get(on_fail, on_fail))
            grabber = Grabber(mode, hwnd)
            rect, rect_l = cfg["region"], cfg["region_l"]

            # ค่าปัจจุบัน (ฝั่งซ้าย) ก่อนเริ่ม Reset
            ent_l, ok_l, img_l = self.read_side(grabber, rect_l, cfg)
            if self.stop_evt.is_set():
                raise StopIteration
            if not ok_l:
                self.status("⚠ อ่านค่าฝั่งซ้ายไม่ครบ หยุดไว้ก่อน")
                self.alert()
                problems = unreadable_problems(cfg, img_l, ent_l)
                ctx = "หยุดก่อนคลิก Reset ครั้งแรก (ยังไม่เสียค่า Reset) · อ่านค่าฝั่งซ้าย (Pre-changes) ไม่ครบ"
                final_msg = "อ่านค่าฝั่งซ้ายไม่ครบ จึงหยุดก่อนเริ่ม"
                raise StopIteration
            done_l, m_l = evaluate(ent_l, cfg)
            score_l = self.hat_score(m_l)
            self.log(f"[ปัจจุบัน] ฝั่งซ้าย {'✓' if done_l else '✗'} {show(ent_l)}")
            if done_l:
                self.log("\n✅ ฝั่งซ้าย (ค่าปัจจุบัน) ตรงเป้าหมายอยู่แล้ว ไม่ต้อง Reset")
                self.status("✅ ฝั่งซ้ายตรงเป้าหมายอยู่แล้ว")
                try:
                    info = explain_result(cfg, ent_l, m_l, 0)
                    info["headline"] = SIDE["L"] + ": " + info["headline"]
                    self.msgs.put(("found", info))
                except Exception:
                    log_error("explain_result")
                self.alert()
                final_msg = "ได้ค่าที่ต้องการแล้ว! ฝั่งซ้าย (ค่าปัจจุบัน) ตรงเป้าหมายอยู่แล้ว ไม่ได้ Reset"
                raise StopIteration

            for i in range(1, cfg["max_resets"] + 1):
                if self.stop_evt.is_set():
                    break
                t_a = time.perf_counter()
                before = grabber.grab(rect)
                if i == 1:
                    pre = diagnose_image(before, mode)
                    if pre:
                        self.log("⚠ ภาพในกรอบอ่านค่าผิดปกติ จึงหยุดก่อนคลิก Reset (ยังไม่เสียค่า Reset)")
                        self.status("⚠ ภาพในกรอบอ่านค่าผิดปกติ หยุดก่อนเริ่ม")
                        self.alert()
                        problems, ctx = pre, "หยุดก่อนคลิก Reset ครั้งแรก (ยังไม่เสียค่า Reset)"
                        final_msg = "หยุดก่อนเริ่ม: ภาพในกรอบอ่านค่าผิดปกติ"
                        break
                do_click(mode, hwnd, cfg["btn"], cfg["click_hold"])
                if cfg["confirm"]:
                    time.sleep(pace(cfg, 0.15, 0.5))
                    do_click(mode, hwnd, cfg["confirm"], cfg["click_hold"])
                changed = wait_for_result(grabber, rect, before, cfg, self.stop_evt)
                if not self.stop_evt.is_set():
                    if changed is None:
                        self.log("⚠ ขนาดภาพจากกรอบอ่านค่าเปลี่ยนไประหว่างสุ่ม")
                        self.status("⚠ ขนาดหน้าต่างเกมเปลี่ยน หยุดไว้ก่อน")
                        self.alert()
                        problems = [make_problem(
                            "ขนาดภาพในกรอบอ่านค่าเปลี่ยนไประหว่างสุ่ม",
                            "หน้าต่างเกมถูกย่อ/ขยาย/เปลี่ยนความละเอียดกลางคัน กรอบอ่านค่าจึงตัดภาพได้ไม่เหมือนเดิม",
                            ["อย่าปรับขนาดหรือย่อหน้าต่างเกมระหว่างสุ่ม", "แท็บ ① → ตั้งปุ่ม/กรอบอ่านค่าใหม่ แล้วกดเริ่มใหม่"], tab="setup")]
                        ctx = f"หยุดที่ Reset ครั้งที่ {i}"
                        final_msg = "ขนาดหน้าต่างเกมเปลี่ยนระหว่างสุ่ม จึงหยุดไว้ก่อน"
                        break
                    if changed:
                        no_change = 0
                    else:
                        no_change += 1
                        self.log(f"⚠ [{i}] คลิก Reset แล้วภาพในกรอบไม่เปลี่ยน (ติดกัน {no_change} ครั้ง)")
                        if no_change >= 3:
                            self.status("⚠ คลิกแล้วภาพไม่เปลี่ยน หยุดไว้ก่อน")
                            self.alert()
                            problems = [click_no_effect_problem(cfg, no_change)]
                            ctx = f"หยุดที่ Reset ครั้งที่ {i} เพื่อไม่ให้เสียค่า Reset เปล่าๆ"
                            final_msg = "คลิก Reset แล้วภาพไม่เปลี่ยนติดกัน 3 ครั้ง จึงหยุดไว้ก่อน"
                            break
                t_b = time.perf_counter()

                ent_r, ok_r, img_r = self.read_side(grabber, rect, cfg)
                t_c = time.perf_counter()
                last_entries = ent_r
                tm = f"  ⏱ รอผล {t_b - t_a:.2f}s · อ่านค่า {t_c - t_b:.2f}s"
                if self.stop_evt.is_set() and not ok_r:
                    break
                if not ok_r:
                    self.msgs.put(("count", i))
                    if img_r is not None:
                        path = self.save_debug(img_r, "debug_fail.png")
                        if path:
                            self.log(f"บันทึกภาพที่อ่านไม่ได้ไว้ที่: {path}")
                    self.log(f"[{i}] อ่านค่าฝั่งขวาไม่ครบ ได้ {sum(1 for e in ent_r if str(e).strip())} รายการ (ต้องเป็น {cfg['total_slots']}): {ent_r}")
                    unread += 1
                    if cfg["on_unreadable"] == "stop" or unread >= 10:
                        self.status("⚠ อ่านค่าไม่ครบ หยุดไว้ก่อน")
                        self.alert()
                        problems = unreadable_problems(cfg, img_r, ent_r)
                        ctx = f"หยุดที่ Reset ครั้งที่ {i} (ยังไม่ได้กดเลือกฝั่ง/Select ในรอบนี้)" + (
                            "" if cfg["on_unreadable"] == "stop" else f" (อ่านค่าไม่ได้ติดกัน {unread} ครั้ง จึงหยุดแม้ตั้งไว้ว่า 'ข้ามแล้วสุ่มต่อ')")
                        final_msg = "อ่านค่าฝั่งขวาไม่ครบ จึงหยุดไว้เพื่อไม่ให้สุ่มทับผลที่อาจดี"
                        break
                    continue
                unread = 0

                done_r, m_r = evaluate(ent_r, cfg)
                score_r = self.hat_score(m_r)
                best_score = max(score_r, score_l) if best_score is None else max(best_score, score_r, score_l)
                self.msgs.put(("tick", {"i": i, "best": best_score, "last": score_r, "goal": goal_n, "summed": False}))
                self.status(f"Reset แล้ว {i} ครั้ง")
                self.log((f"[{i}] {'✓' if done_r else '✗'} ขวา {show(ent_r)}" if cfg["show_raw"] else f"[{i}] {'✓' if done_r else '✗'}") + tm)

                if done_r:
                    self.log(f"→ ฝั่งขวาตรงเป้าหมาย: คลิกเลือกฝั่งขวา + Select")
                    self.hat_choose(cfg, "R")
                    self.log(f"\n✅ ได้ค่าที่ต้องการแล้ว! (Reset {i} ครั้ง)")
                    for s_ in cfg["slots"]:
                        self.log(f"   ช่อง {s_}: {ent_r[s_ - 1]}")
                    self.status(f"✅ สำเร็จ! Reset {i} ครั้ง")
                    try:
                        info = explain_result(cfg, ent_r, m_r, i)
                        info["headline"] = SIDE["R"] + ": " + info["headline"]
                        info["why"] += " · โปรแกรมคลิกเลือกฝั่งขวา + กด Select ให้แล้ว (ตรวจในเกมอีกครั้งว่าค่าเข้าตัวแล้ว)"
                        self.msgs.put(("found", info))
                    except Exception:
                        log_error("explain_result")
                    self.alert()
                    final_msg = f"ได้ค่าที่ต้องการแล้ว! (Reset {i} ครั้ง) เลือกฝั่งขวา + Select ให้แล้ว"
                    break

                # ยังไม่ตรง: เลือกฝั่ง + Select ตามที่ตั้งไว้ แล้วค่อย Reset ต่อ
                if on_fail == "none":
                    continue
                side = "R" if (on_fail == "right" or (on_fail == "better" and score_r > score_l)) else "L"
                if self.stop_evt.is_set():
                    break
                self.hat_choose(cfg, side)
                if side == "R":
                    ent_l, score_l = ent_r, score_r      # ฝั่งขวาที่เลือก กลายเป็นค่าปัจจุบัน (ฝั่งซ้าย) ของรอบถัดไป
                self.log(f"   เลือก {SIDE[side]} + Select (ซ้าย {int(score_l)} แถว · ขวา {int(score_r)} แถว ตรงเป้า)")
            else:
                self.status("ครบจำนวนครั้งสูงสุดแล้ว")
                final_msg = "ครบจำนวนครั้งสูงสุดแล้ว แต่ยังไม่ได้ค่าที่ต้องการ"
                problems = [max_reached_problem(cfg, cfg["max_resets"], last_entries, best_score)]
                ctx = "โปรแกรมทำงานปกติ แต่ยังไม่เจอค่าที่ตรงเงื่อนไข"
        except StopIteration:
            pass
        except pyautogui.FailSafeException as e:
            self.log("หยุดฉุกเฉิน (เมาส์ชนมุมซ้ายบนสุด)")
            self.status("หยุดฉุกเฉิน")
            problems = [exception_problem(e, cfg)]
            final_msg = "หยุดฉุกเฉิน: เมาส์ชนมุมซ้ายบนสุดของจอ"
        except Exception as e:
            if is_access_denied(e):
                self.log("⚠ ส่งคลิกเข้าเกมไม่ได้ (Access is denied): เกมรันด้วยสิทธิ์ Administrator แต่ BeeHappy ไม่ใช่")
                self.status("⚠ ต้องรัน BeeHappy แบบ Administrator")
                self.msgs.put(("admin", None))
            else:
                log_error("run_loop_hat")
                self.log(f"เกิดข้อผิดพลาด: {e}")
                self.status("เกิดข้อผิดพลาด")
                problems = [exception_problem(e, cfg)]
                final_msg = "หยุดเพราะเกิดข้อผิดพลาด"
                self.alert()
        finally:
            if grabber:
                grabber.close()
            if self.stop_evt.is_set() and not final_msg:
                self.status("หยุดแล้ว")
            if problems:
                self.msgs.put(("problems_final", (problems, ctx)))
            self.msgs.put(("done", final_msg))


# =====================================================================================================
#  Launcher · หน้าเปิดโปรแกรมก่อนเข้าหน้าหลัก  (Splash + ตรวจความพร้อมของระบบ)
#  วาดทุกอย่างด้วย Canvas เหมือนหน้าหลัก และ "ทำลายทิ้งทั้งหมด" ก่อนสร้าง App()
#  จึงไม่เกิด  _tkinter.TclError: image "pyimageNN" does not exist  /  invalid command name  แบบรันเชอร์เก่า
#  • กด Enter = เข้าโปรแกรม · Esc = ออก · ลากหน้าต่างได้ · ติ๊ก "ไม่ต้องแสดงหน้านี้อีก" เพื่อข้าม (กด Shift ค้างตอนเปิดเพื่อเรียกกลับมา)
# =====================================================================================================
# =====================================================================================================
#  โหมด Auto Click — คลิกหลายจุดตามลำดับ (เช่น กด "+" แล้วกด "ยืนยัน")
#  • อัดขั้นตอนจากการคลิกจริง (จำตำแหน่ง + จังหวะเวลา) แล้วแก้เวลาต่อขั้นเองได้
#  • โหมดหลังวินโดว์: ส่งคลิกเข้าหน้าต่างเกมโดยตรง เมาส์ไม่ขยับ ใช้เครื่องทำอย่างอื่นได้ (หรือเลือกเมาส์จริงก็ได้)
#  • ตั้งปุ่มลัดได้ทั้งคีย์บอร์ดและปุ่มเมาส์ (ปุ่มกลาง / ปุ่มข้าง 1-2)   • ไม่ต้องติดตั้งไลบรารีเพิ่ม (ใช้ ctypes ล้วน)
# =====================================================================================================
try:
    from ctypes import wintypes as _wt
    _u = ctypes.WinDLL("user32") if os.name == "nt" else None
    if _u:
        _u.PostMessageW.argtypes = [_wt.HWND, _wt.UINT, _wt.WPARAM, _wt.LPARAM]
        _u.PostMessageW.restype = _wt.BOOL
        _u.WindowFromPoint.argtypes = [_wt.POINT]
        _u.WindowFromPoint.restype = _wt.HWND
        _u.ScreenToClient.argtypes = [_wt.HWND, ctypes.POINTER(_wt.POINT)]
        _u.ClientToScreen.argtypes = [_wt.HWND, ctypes.POINTER(_wt.POINT)]
        _u.GetAncestor.argtypes = [_wt.HWND, _wt.UINT]
        _u.GetAncestor.restype = _wt.HWND
        _u.IsWindow.argtypes = [_wt.HWND]
        _u.GetWindowTextW.argtypes = [_wt.HWND, _wt.LPWSTR, ctypes.c_int]
        _u.GetClassNameW.argtypes = [_wt.HWND, _wt.LPWSTR, ctypes.c_int]
        _u.FindWindowW.argtypes = [_wt.LPCWSTR, _wt.LPCWSTR]
        _u.FindWindowW.restype = _wt.HWND
        _u.ChildWindowFromPointEx.argtypes = [_wt.HWND, _wt.POINT, _wt.UINT]
        _u.ChildWindowFromPointEx.restype = _wt.HWND
        _u.MapWindowPoints.argtypes = [_wt.HWND, _wt.HWND, ctypes.POINTER(_wt.POINT), _wt.UINT]
        _u.GetCursorPos.argtypes = [ctypes.POINTER(_wt.POINT)]
        _u.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
        _u.mouse_event.argtypes = [_wt.DWORD, _wt.DWORD, _wt.DWORD, _wt.DWORD, ctypes.c_size_t]
        _u.GetAsyncKeyState.argtypes = [ctypes.c_int]
        _u.GetAsyncKeyState.restype = ctypes.c_short
except Exception:
    _u = None

VK_SPECIAL = {
    0x04: "Mouse Middle", 0x05: "Mouse Side 1 (Back)", 0x06: "Mouse Side 2 (Forward)",
    0x08: "Backspace", 0x09: "Tab", 0x0D: "Enter", 0x10: "Shift", 0x11: "Ctrl", 0x12: "Alt", 0x13: "Pause",
    0x14: "CapsLock", 0x20: "Space", 0x21: "PageUp", 0x22: "PageDown", 0x23: "End", 0x24: "Home",
    0x25: "←", 0x26: "↑", 0x27: "→", 0x28: "↓", 0x2D: "Insert", 0x2E: "Delete", 0x90: "NumLock",
    0x91: "ScrollLock", 0xBA: ";", 0xBB: "=", 0xBC: ",", 0xBD: "-", 0xBE: ".", 0xBF: "/", 0xC0: "`",
    0xDB: "[", 0xDC: "\\", 0xDD: "]", 0xDE: "'", 0x6A: "Num *", 0x6B: "Num +", 0x6D: "Num -", 0x6E: "Num .", 0x6F: "Num /",
}


def vk_name(vk):
    if 0x30 <= vk <= 0x39 or 0x41 <= vk <= 0x5A:
        return chr(vk)
    if 0x70 <= vk <= 0x87:
        return "F%d" % (vk - 0x6F)
    if 0x60 <= vk <= 0x69:
        return "Num %d" % (vk - 0x60)
    return VK_SPECIAL.get(vk, "VK 0x%02X" % vk)


def _win_text(h):
    b = ctypes.create_unicode_buffer(256)
    _u.GetWindowTextW(h, b, 256)
    return b.value


def _win_class(h):
    b = ctypes.create_unicode_buffer(256)
    _u.GetClassNameW(h, b, 256)
    return b.value


def _top_of(h):
    return _u.GetAncestor(h, 2) or h


def _child_at(top, cx, cy):
    """หาหน้าต่างลูกที่ลึกที่สุดตรงพิกัด (cx,cy) ของ client หน้าต่างหลัก — ไม่ขึ้นกับว่ามีอะไรบังอยู่หรือไม่"""
    pt, h = _wt.POINT(int(cx), int(cy)), top
    for _ in range(12):
        c = _u.ChildWindowFromPointEx(h, pt, 1)    # 1 = CWP_SKIPINVISIBLE
        if not c or c == h:
            break
        _u.MapWindowPoints(h, c, ctypes.byref(pt), 1)
        h = c
    return h, pt.x, pt.y


def _bg_click(st):
    """ส่งคลิกเข้าหน้าต่างเป้าหมายโดยตรง (ไม่ขยับเมาส์จริง)"""
    down, up, mk = (0x0204, 0x0205, 0x0002) if st["btn"] == "right" else (0x0201, 0x0202, 0x0001)
    lp = ((st["y"] & 0xFFFF) << 16) | (st["x"] & 0xFFFF)
    _u.PostMessageW(st["hwnd"], 0x0200, 0, lp)      # WM_MOUSEMOVE
    _u.PostMessageW(st["hwnd"], down, mk, lp)
    time.sleep(0.012)
    _u.PostMessageW(st["hwnd"], up, 0, lp)


def _cursor_click(st):
    """คลิกด้วยเมาส์จริง ที่ตำแหน่งในหน้าต่างเป้าหมาย (ตามหน้าต่างที่ย้ายไปแล้ว)"""
    pt = _wt.POINT(int(st["tx"]), int(st["ty"]))
    _u.ClientToScreen(st["top"], ctypes.byref(pt))
    _u.SetCursorPos(pt.x, pt.y)
    d, u = (0x8, 0x10) if st["btn"] == "right" else (0x2, 0x4)
    _u.mouse_event(d, 0, 0, 0, 0)
    time.sleep(0.02)
    _u.mouse_event(u, 0, 0, 0, 0)


class ClickerApp(tk.Tk):
    STEP_KEYS = ("title", "cls", "tx", "ty", "delay", "btn")

    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} {APP_VERSION} · Auto Click")
        try:
            SC[0] = max(1.0, min(2.5, self.winfo_fpixels("1i") / 96.0))
        except Exception:
            SC[0] = 1.0
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        ww, wh = min(px(1180), sw - 40), min(px(780), sh - 80)
        self.geometry(f"{ww}x{wh}+{max(0, (sw - ww) // 2)}+{max(0, (sh - wh) // 3)}")
        self.minsize(min(px(1000), sw - 40), min(px(620), sh - 100))
        fams = set(tkfont.families(self))
        self.fam = next((f for f in ("Leelawadee UI", "Segoe UI", "Tahoma") if f in fams), "TkDefaultFont")
        self.mono = "Consolas" if "Consolas" in fams else "Courier New"
        self.theme = load_theme()
        self.P = PALETTES[self.theme]
        self.ready = False
        cfg = self.load_cfg()
        self.steps = cfg["steps"]
        self.hotkey = cfg["hotkey"]
        self.q = queue.Queue()
        self.stop_evt, self.quit_evt = threading.Event(), threading.Event()
        self.running = self.recording = self.cap_hotkey = False
        self._prime = True
        self.rec_last, self.hud, self.ignore_tops = None, None, set()
        self.rounds = self.clicks = 0
        self.t0 = None
        self.v_interval = self.sv(str(cfg["interval"]))
        self.v_jitter = self.sv(str(cfg["jitter"]))
        self.v_repeat = self.sv(str(cfg["repeat"]))
        self.v_cmode = self.sv(cfg["cmode"])
        self.v_hmode = self.sv(cfg["hmode"])
        self.v_delay = self.sv("0")
        for v in (self.v_interval, self.v_jitter, self.v_repeat, self.v_cmode, self.v_hmode):
            v.trace_add("write", lambda *a: self.save_cfg())
        self.gif_frames, self.anim_delay = load_gif(res_path(GIF_NAME))
        self.anim, self.anim_idx = [], 0
        try:
            ico = res_path(ICO_NAME)
            if ico and os.name == "nt":
                self.iconbitmap(ico)
        except Exception:
            pass
        self.build()
        self.bind_all("<MouseWheel>", self.on_wheel)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        threading.Thread(target=self.poll_loop, daemon=True).start()
        self.after(30, self.pump)
        self.after(self.anim_delay, self.tick_anim)
        self.after(400, self.tick_time)
        if _u is None:
            self.log("⚠ โหมดนี้ใช้ได้เฉพาะ Windows", "warn")
        else:
            self.log("พร้อมใช้งาน · กด ● อัดขั้นตอน แล้วคลิกจริงในเกม", "info")

    # ------------------------------------------------------------ ตัวช่วยหน้าตา (ชุดเดียวกับหน้าหลัก)
    def fnt(self, size=10, bold=False):
        return (self.fam, size, "bold") if bold else (self.fam, size)

    def sv(self, value=""):
        return tk.StringVar(self, value=value)

    def lbl(self, parent, text, size=10, bold=False, muted=False, color=None, bg=None, **kw):
        P = self.P
        return tk.Label(parent, text=text, font=self.fnt(size, bold), bg=bg or parent.cget("bg"),
                        fg=color or (P["muted"] if muted else P["text"]), **kw)

    def btn(self, parent, text, cmd, kind="primary", w=None, h=36, size=10, tip=None):
        b = Btn(parent, text, cmd, self.P, self.fnt(size, True), kind=kind, w=w, h=h)
        if tip:
            Tip(b, tip, self.P, self.fnt(9))
        return b

    def card(self, parent, title, hint="", num=None):
        P = self.P
        outer = tk.Frame(parent, bg=P["line"])
        outer.pack(fill="x", padx=(0, 4), pady=(0, 14))
        inner = tk.Frame(outer, bg=P["surface"])
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        head = tk.Frame(inner, bg=P["surface"])
        head.pack(fill="x", padx=18, pady=(14, 2))
        if num:
            tk.Label(head, text=str(num), font=self.fnt(10, True), bg=P["accent"], fg=P["on_accent"], width=2).pack(side="left", padx=(0, 10))
        self.lbl(head, title, 12, True, bg=P["surface"]).pack(side="left")
        if hint:
            self.lbl(head, hint, 9, muted=True, bg=P["surface"]).pack(side="left", padx=(12, 0))
        body = tk.Frame(inner, bg=P["surface"])
        body.pack(fill="x", padx=18, pady=(8, 16))
        return body

    def on_wheel(self, e):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except Exception:
            return
        while w is not None:
            s = getattr(w, "_scroll", None)
            if s is not None:
                s.wheel(e)
                return
            if isinstance(w, (tk.Text, tk.Listbox)):
                return
            w = getattr(w, "master", None)

    # ------------------------------------------------------------ ตั้งค่า
    def load_cfg(self):
        cfg = {"interval": "100", "jitter": "0", "repeat": "0", "cmode": "bg", "hmode": "toggle",
               "hotkey": 0x75, "steps": []}      # 0x75 = F6
        try:
            saved = json.loads(store_get("autoclick", "settings_autoclick.json"))
            for k in cfg:
                if k in saved:
                    cfg[k] = saved[k]
        except Exception:
            pass
        steps = []
        for s in cfg["steps"] if isinstance(cfg["steps"], list) else []:
            try:
                steps.append({"title": str(s.get("title", "")), "cls": str(s.get("cls", "")),
                              "tx": int(s["tx"]), "ty": int(s["ty"]), "delay": max(0, int(s.get("delay", 0))),
                              "btn": "right" if s.get("btn") == "right" else "left"})
            except Exception:
                pass
        cfg["steps"] = steps
        try:
            cfg["hotkey"] = int(cfg["hotkey"])
        except Exception:
            cfg["hotkey"] = 0x75
        if cfg["cmode"] not in ("bg", "cursor"):
            cfg["cmode"] = "bg"
        if cfg["hmode"] not in ("toggle", "hold"):
            cfg["hmode"] = "toggle"
        return cfg

    def save_cfg(self):
        if not self.ready:
            return
        try:
            data = {"interval": self.v_interval.get(), "jitter": self.v_jitter.get(), "repeat": self.v_repeat.get(),
                    "cmode": self.v_cmode.get(), "hmode": self.v_hmode.get(), "hotkey": self.hotkey,
                    "steps": [{k: s[k] for k in self.STEP_KEYS} for s in self.steps]}
            store_set("autoclick", json.dumps(data, ensure_ascii=False))
        except Exception as e:
            self.log(f"บันทึกค่าไม่ได้: {e}", "warn")

    # ------------------------------------------------------------ สร้างหน้าตา
    def build(self):
        P = self.P
        self.configure(bg=P["bg"])
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=0)
        self.rowconfigure(0, weight=1)
        self.build_rail()
        self.build_main()
        self.build_deck()
        self.ready = True
        self.refresh_steps()
        self.refresh_hotkey()
        self.set_running_ui(False)
        self.after(80, lambda: dark_titlebar(self, P["dark"]))

    def build_rail(self):
        P = self.P
        rail = tk.Frame(self, bg=P["rail"], width=px(104))
        rail.grid(row=0, column=0, sticky="ns")
        rail.pack_propagate(False)
        if self.gif_frames:
            frames = tk_frames(self.gif_frames, px(62), P["rail"])
            lb = tk.Label(rail, image=frames[0], bg=P["rail"], bd=0)
            lb.pack(pady=(18, 4))
            self.anim.append((lb, frames))
        tk.Label(rail, text="BEE HAPPY", font=self.fnt(8, True), bg=P["rail"],
                 fg=mixc(P["rail"], P["rail_fg"], .6)).pack(pady=(0, 14))
        hb = HexBtn(rail, P, PROFILES[CLICKER_KEY]["icon"], PROFILES[CLICKER_KEY]["name"],
                    lambda: self.warn("เปลี่ยนโหมดได้ที่หน้า Launcher · กดปุ่ม 'เปลี่ยนโหมด' ด้านล่าง"),
                    (self.fam, 18), self.fnt(8, True))
        hb.pack(pady=(6, 1))
        tk.Frame(rail, bg=mixc(P["rail"], P["rail_fg"], .18), height=1, width=px(60)).pack(pady=(14, 10))
        back = HexBtn(rail, P, "⇄", "เปลี่ยนโหมด", self.back_to_launcher, (self.fam, 18), self.fnt(8, True))
        back.pack(pady=1)
        Tip(back, "กลับไปหน้า Launcher เพื่อเลือกโหมดใหม่", P, self.fnt(9))
        tk.Label(rail, text="v" + APP_VERSION, font=self.fnt(8), bg=P["rail"],
                 fg=mixc(P["rail"], P["rail_fg"], .45)).pack(side="bottom", pady=12)

    def build_main(self):
        P = self.P
        main = tk.Frame(self, bg=P["bg"])
        main.grid(row=0, column=1, sticky="nsew")
        hdr = tk.Frame(main, bg=P["bg"])
        hdr.pack(fill="x", padx=28, pady=(22, 4))
        tk.Label(hdr, text="🖱  Auto Click", font=self.fnt(24, True), bg=P["bg"], fg=P["text"], anchor="w").pack(anchor="w")
        tk.Label(hdr, text=PROFILES[CLICKER_KEY]["tagline"], font=self.fnt(10), bg=P["bg"], fg=P["muted"],
                 anchor="w").pack(anchor="w")
        self.lbl_warn = tk.Label(main, text="", font=self.fnt(10, True), bg=P["bg"], fg=P["warn"], anchor="w")
        self.lbl_warn.pack(fill="x", padx=28, pady=(6, 0))
        tk.Frame(main, bg=P["line"], height=1).pack(fill="x", padx=28, pady=(6, 0))
        sc = Scroll(main, P)
        sc.pack(fill="both", expand=True, padx=(28, 20), pady=(14, 0))
        body = sc.body

        # ---- 1) ขั้นตอน
        b = self.card(body, "ขั้นตอนการคลิก", "อัดจากการคลิกจริงในเกม · คลิกเรียงตามลำดับ", 1)
        Seg(b, self.v_cmode, [("bg", "หลังวินโดว์ · เมาส์ไม่ขยับ"), ("cursor", "เมาส์จริง")],
            P, self.fnt(10, True), pad=16).pack(anchor="w")
        self.lbl(b, "หลังวินโดว์ = ส่งคลิกเข้าเกมตรงๆ เปิดโปรแกรมอื่นทับ/ไปทำอย่างอื่นได้ (เกมบางตัวไม่รับ)  ·  "
                    "เมาส์จริง = เมาส์ขยับไปคลิกจริง ต้องเห็นเกมบนจอ",
                 9, muted=True, wraplength=px(640), justify="left").pack(anchor="w", pady=(8, 10))
        lf = tk.Frame(b, bg=P["line"], padx=1, pady=1)
        lf.pack(fill="x")
        self.lb = tk.Listbox(lf, height=6, bg=P["field"], fg=P["text"], selectbackground=P["accent"],
                             selectforeground=P["on_accent"], font=self.fnt(10), bd=0, highlightthickness=0,
                             activestyle="none", exportselection=False)
        self.lb.pack(fill="x")
        self.lb.bind("<<ListboxSelect>>", lambda e: self.on_select())
        row = tk.Frame(b, bg=P["surface"])
        row.pack(fill="x", pady=(10, 0))
        self.btn(row, "●  อัดขั้นตอน", self.begin_rec, "primary", h=34,
                 tip="ซ่อนโปรแกรม แล้วคลิกจริงในเกมตามลำดับ (เช่น + แล้ว ยืนยัน) จบด้วยการกด Esc").pack(side="left")
        self.btn(row, "ลบอันสุดท้าย", self.remove_last, "ghost", h=34).pack(side="left", padx=8)
        self.btn(row, "ล้างทั้งหมด", self.clear_steps, "ghost", h=34).pack(side="left")
        self.btn(row, "ทดสอบ 1 รอบ", lambda: self.start(once=True), "soft", h=34).pack(side="right")
        self.sep(b)
        row = tk.Frame(b, bg=P["surface"])
        row.pack(fill="x")
        self.lbl(row, "รอก่อนคลิกขั้นที่เลือก (ms)", 10, True, bg=P["surface"]).pack(side="left")
        Field(row, self.v_delay, P, self.fnt(10, True), width=8, justify="center").pack(side="left", padx=10)
        self.btn(row, "ตั้งค่า", self.set_delay, "primary", h=32).pack(side="left")
        self.btn(row, "ตั้งเท่ากันทุกขั้น", self.set_all_delay, "ghost", h=32).pack(side="left", padx=8)
        self.lbl(b, "1000 ms = 1 วินาที · ใส่ 0 = คลิกต่อทันที · ตั้งเร็วเกินไปหน้าต่างยืนยันอาจยังไม่ขึ้น ลองลดทีละนิดจนเจอค่าที่เร็วสุดที่ยังติด",
                 9, muted=True, wraplength=px(640), justify="left").pack(anchor="w", pady=(8, 0))

        # ---- 2) จังหวะรอบ
        b = self.card(body, "จังหวะการวนรอบ", "1 รอบ = คลิกครบทุกขั้นตอน", 2)
        row = tk.Frame(b, bg=P["surface"])
        row.pack(fill="x")
        for text, var, w in (("พักก่อนรอบถัดไป (ms)", self.v_interval, 8), ("สุ่ม ± (ms)", self.v_jitter, 6),
                             ("จำนวนรอบ (0 = ไม่จำกัด)", self.v_repeat, 6)):
            self.lbl(row, text, 10, True, bg=P["surface"]).pack(side="left")
            Field(row, var, P, self.fnt(10, True), width=w, justify="center").pack(side="left", padx=(8, 22))

        # ---- 3) ปุ่มลัด
        b = self.card(body, "ปุ่มลัดเริ่ม / หยุด", "ใช้ปุ่มข้างเมาส์ได้ · ทำงานแม้โปรแกรมไม่ได้อยู่ด้านหน้า", 3)
        row = tk.Frame(b, bg=P["surface"])
        row.pack(fill="x")
        self.lbl_hk = tk.Label(row, text="", font=self.fnt(13, True), bg=P["surface2"], fg=P["accent_dk"],
                               padx=18, pady=8)
        self.lbl_hk.pack(side="left")
        self.btn_hk = self.btn(row, "ตั้งปุ่มลัด", self.begin_cap, "primary", h=34,
                               tip="กดปุ่มนี้ แล้วกดคีย์ / ปุ่มกลาง / ปุ่มข้างเมาส์ที่ต้องการ (Esc = ยกเลิก)")
        self.btn_hk.pack(side="left", padx=12)
        self.lbl(b, "รูปแบบ", 9, muted=True, bg=P["surface"]).pack(anchor="w", pady=(12, 4))
        Seg(b, self.v_hmode, [("toggle", "กดเปิด / กดปิด"), ("hold", "กดค้างไว้ถึงคลิก")],
            P, self.fnt(10, True), pad=16).pack(anchor="w")
        self.lbl(b, "ถ้าเกมใช้ปุ่มนั้นอยู่แล้ว ให้เลือกปุ่มอื่น (เช่น ปุ่มข้างเมาส์ หรือ F6)",
                 9, muted=True, wraplength=px(640), justify="left").pack(anchor="w", pady=(8, 0))

    def sep(self, parent):
        tk.Frame(parent, bg=self.P["line"], height=1).pack(fill="x", pady=10)

    def build_deck(self):
        P = self.P
        wrap = tk.Frame(self, bg=P["line"], width=px(392))
        wrap.grid(row=0, column=2, sticky="ns")
        wrap.pack_propagate(False)
        deck = tk.Frame(wrap, bg=P["surface"])
        deck.pack(fill="both", expand=True, padx=(1, 0))
        self.lbl_state = tk.Label(deck, text="● พร้อมใช้งาน", font=self.fnt(16, True), bg=P["surface"], fg=P["ok"])
        self.lbl_state.pack(pady=(26, 14))
        r = tk.Frame(deck, bg=P["surface"])
        r.pack(fill="x", padx=20)
        self.btn_start = self.btn(r, "▶   เริ่มคลิก", self.start, "primary", h=46, size=12)
        self.btn_start.pack(fill="x")
        self.btn_stop = self.btn(r, "■   หยุด", self.stop, "danger", h=42, size=11)
        self.btn_stop.pack(fill="x", pady=(8, 0))
        st = tk.Frame(deck, bg=P["surface2"])
        st.pack(fill="x", padx=20, pady=(18, 0))
        self.stat = {}
        for i, (key, title) in enumerate((("rounds", "รอบ"), ("clicks", "คลิก"), ("time", "เวลา"))):
            c = tk.Frame(st, bg=P["surface2"])
            c.pack(side="left", expand=True, fill="x", pady=12)
            self.stat[key] = tk.Label(c, text="0", font=self.fnt(16, True), bg=P["surface2"], fg=P["text"])
            self.stat[key].pack()
            tk.Label(c, text=title, font=self.fnt(9), bg=P["surface2"], fg=P["muted"]).pack()
        self.lbl(deck, "บันทึกการทำงาน", 9, True, muted=True, bg=P["surface"]).pack(anchor="w", padx=20, pady=(18, 4))
        lf = tk.Frame(deck, bg=P["surface"])
        lf.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.logbox = tk.Text(lf, bg=P["logbg"], fg=P["logfg"], font=(self.mono, 9), bd=0, highlightthickness=0,
                              wrap="word", state="disabled", padx=10, pady=8)
        self.logbox.pack(fill="both", expand=True)
        for tag, col in LOG_COL.items():
            self.logbox.tag_config(tag, foreground=col)

    # ------------------------------------------------------------ สถานะ / บันทึก
    def log(self, msg, tag=None):
        try:
            self.logbox.config(state="normal")
            self.logbox.insert("end", time.strftime("[%H:%M:%S] ") + msg + "\n", tag or ())
            self.logbox.see("end")
            self.logbox.config(state="disabled")
        except Exception:
            pass

    def warn(self, text):
        try:
            self.lbl_warn.config(text="⚠  " + text)
            self.after(6000, lambda: self.lbl_warn.config(text=""))
        except tk.TclError:
            pass
        self.log(text, "warn")

    def set_running_ui(self, on):
        P = self.P
        try:
            self.btn_start.set_enabled(not on)
            self.btn_stop.set_enabled(on)
            self.lbl_state.config(text="● กำลังคลิก" if on else "● พร้อมใช้งาน", fg=P["accent_dk"] if on else P["ok"])
        except tk.TclError:
            pass

    def tick_anim(self):
        for lb, frames in self.anim:
            try:
                lb.config(image=frames[self.anim_idx % len(frames)])
            except tk.TclError:
                pass
        self.anim_idx += 1
        self.after(self.anim_delay, self.tick_anim)

    def tick_time(self):
        if self.running and self.t0:
            s = int(time.time() - self.t0)
            self.stat["time"].config(text="%d:%02d" % (s // 60, s % 60))
        self.after(400, self.tick_time)

    # ------------------------------------------------------------ รายการขั้นตอน
    def refresh_steps(self, select=None):
        self.lb.delete(0, "end")
        for i, st in enumerate(self.steps, 1):
            self.lb.insert("end", "%d.  %s   (%d, %d)   %s   ⏱ %d ms" % (
                i, (st["title"] or st["cls"] or "?")[:26], st["tx"], st["ty"],
                "คลิกขวา" if st["btn"] == "right" else "คลิกซ้าย", st["delay"]))
        if select is not None and 0 <= select < len(self.steps):
            self.lb.selection_set(select)

    def on_select(self):
        sel = self.lb.curselection()
        if sel:
            self.v_delay.set(str(self.steps[sel[0]]["delay"]))

    def parse_delay(self):
        try:
            return max(0, min(600000, int(float(self.v_delay.get()))))
        except Exception:
            return None

    def set_delay(self):
        sel, d = self.lb.curselection(), self.parse_delay()
        if not sel or d is None:
            self.warn("คลิกเลือกขั้นตอนในรายการ แล้วใส่ตัวเลข ms ก่อน")
            return
        self.steps[sel[0]]["delay"] = d
        self.refresh_steps(sel[0])
        self.save_cfg()

    def set_all_delay(self):
        d = self.parse_delay()
        if d is None or not self.steps:
            return
        for st in self.steps:
            st["delay"] = d
        self.refresh_steps()
        self.save_cfg()

    def remove_last(self):
        if self.steps and not self.running:
            self.steps.pop()
            self.refresh_steps()
            self.save_cfg()

    def clear_steps(self):
        if not self.running:
            self.steps = []
            self.refresh_steps()
            self.save_cfg()

    # ------------------------------------------------------------ อัดขั้นตอน
    def begin_rec(self):
        if self.running:
            self.warn("หยุดก่อนแล้วค่อยอัดขั้นตอน")
            return
        if _u is None:
            return
        self.steps = []
        self.refresh_steps()
        self.rec_last = None
        self.ignore_tops = {_top_of(self.winfo_id())}
        P = self.P
        self.hud = tk.Toplevel(self)
        self.hud.overrideredirect(True)
        self.hud.attributes("-topmost", True)
        self.hud_lbl = tk.Label(self.hud, text="", font=self.fnt(11, True), bg=P["accent"], fg=P["on_accent"],
                                padx=16, pady=10, justify="left")
        self.hud_lbl.pack()
        self.hud.geometry("+20+20")
        self.hud_update()
        self.hud.update_idletasks()
        self.ignore_tops.add(_top_of(self.hud.winfo_id()))
        self.withdraw()

        def go():
            self._prime = True
            self.recording = True
        self.after(450, go)

    def hud_update(self):
        try:
            self.hud_lbl.config(text="● กำลังอัด  (%d ขั้นตอน)\nคลิกในเกมตามลำดับ แล้วกด Esc เพื่อจบ" % len(self.steps))
        except Exception:
            pass

    def end_rec(self):
        self.recording = False
        self._prime = True
        try:
            if self.hud:
                self.hud.destroy()
        except Exception:
            pass
        self.hud = None
        self.deiconify()
        self.lift()
        self.refresh_steps()
        self.save_cfg()
        self.log("อัดเสร็จ %d ขั้นตอน · ปรับเวลาในแต่ละขั้นได้ด้านล่าง" % len(self.steps), "ok")

    def rec_click(self, left):
        """เรียกจากเธรดอ่านเมาส์: จดหน้าต่าง + ตำแหน่ง + จังหวะเวลา ณ ขณะกด"""
        now = time.perf_counter()
        pt = _wt.POINT()
        _u.GetCursorPos(ctypes.byref(pt))
        h = _u.WindowFromPoint(pt)
        if not h:
            return
        top = _top_of(h)
        if top in self.ignore_tops:
            return
        cp = _wt.POINT(pt.x, pt.y)
        _u.ScreenToClient(top, ctypes.byref(cp))
        delay = 0 if self.rec_last is None else int(min(10000, max(50, (now - self.rec_last) * 1000)))
        self.rec_last = now
        self.q.put(("rec_click", {"title": _win_text(top), "cls": _win_class(top), "tx": cp.x, "ty": cp.y,
                                  "delay": delay, "btn": "left" if left else "right", "top": top}))

    # ------------------------------------------------------------ ปุ่มลัด
    def refresh_hotkey(self):
        self.lbl_hk.config(text=vk_name(self.hotkey))

    def begin_cap(self):
        if self.running or self.recording:
            return
        self.lbl_hk.config(text="กดปุ่มที่ต้องการ…  (Esc = ยกเลิก)")
        self._prime = True
        self.cap_hotkey = True

    def on_hotkey(self, pressed):
        if self.recording or self.cap_hotkey:
            return
        if self.v_hmode.get() == "toggle":
            if pressed:
                self.stop() if self.running else self.start()
        else:
            self.start() if pressed else self.stop()

    # ------------------------------------------------------------ เธรดอ่านปุ่ม/เมาส์ (ไม่ต้องใช้ไลบรารีเพิ่ม)
    def poll_loop(self):
        if _u is None:
            return
        gas = _u.GetAsyncKeyState
        prev = {}
        while not self.quit_evt.is_set():
            time.sleep(0.004)
            try:
                if self._prime:
                    prev = {vk: bool(gas(vk) & 0x8000) for vk in range(1, 255)}
                    self._prime = False
                    continue
                if self.cap_hotkey:
                    vks = range(3, 255)
                elif self.recording:
                    vks = (1, 2, 0x1B)
                else:
                    vks = (self.hotkey,)
                cur = {vk: bool(gas(vk) & 0x8000) for vk in vks}
                downs = [vk for vk, d in cur.items() if d and not prev.get(vk)]
                ups = [vk for vk, d in cur.items() if not d and prev.get(vk)]
                prev.update(cur)
                if self.cap_hotkey:
                    if 0x1B in downs:
                        self.cap_hotkey = False
                        self.q.put(("hk_cancel", None))
                    elif downs:
                        self.cap_hotkey = False
                        self.q.put(("hk_set", downs[0]))
                    continue
                if self.recording:
                    if 0x1B in downs:
                        self.recording = False
                        self.q.put(("rec_end", None))
                        continue
                    for vk in downs:
                        if vk in (1, 2):
                            self.rec_click(vk == 1)
                    continue
                if self.hotkey in downs:
                    self.q.put(("hk", True))
                if self.hotkey in ups:
                    self.q.put(("hk", False))
            except Exception:
                time.sleep(0.05)

    def pump(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "hk":
                    self.on_hotkey(val)
                elif kind == "hk_set":
                    self.hotkey = val
                    self._prime = True
                    self.refresh_hotkey()
                    self.save_cfg()
                    self.log("ตั้งปุ่มลัดเป็น " + vk_name(val), "ok")
                elif kind == "hk_cancel":
                    self._prime = True
                    self.refresh_hotkey()
                elif kind == "rec_click":
                    self.steps.append(val)
                    self.hud_update()
                elif kind == "rec_end":
                    self.end_rec()
                elif kind == "count":
                    self.stat["rounds"].config(text=str(val[0]))
                    self.stat["clicks"].config(text=str(val[1]))
                elif kind == "warn":
                    self.warn(val)
                elif kind == "done":
                    self.running = False
                    self.set_running_ui(False)
                    self.log(val, "info")
        except queue.Empty:
            pass
        self.after(20, self.pump)

    # ------------------------------------------------------------ เริ่ม / หยุดคลิก
    @staticmethod
    def num(var, default, lo=0, hi=10 ** 7):
        try:
            return max(lo, min(hi, int(float(var.get()))))
        except Exception:
            return default

    def resolve_steps(self):
        """หาหน้าต่างเกมของทุกขั้นตอนใหม่ทุกครั้งที่เริ่ม (เปิดเกมใหม่/หน้าต่างเปลี่ยนก็ยังใช้ได้)"""
        for i, st in enumerate(self.steps, 1):
            top = st.get("top")
            if not (top and _u.IsWindow(top)):
                top = _u.FindWindowW(st["cls"] or None, st["title"] or None) or \
                      (_u.FindWindowW(st["cls"], None) if st["cls"] else None)
                if not top:
                    return False, "ไม่พบหน้าต่างของขั้นที่ %d (%s) · เปิดเกมก่อน หรืออัดใหม่" % (i, st["title"] or st["cls"])
                st["top"] = top
            h, x, y = _child_at(top, st["tx"], st["ty"])
            st["hwnd"], st["x"], st["y"] = h, x, y
        return True, ""

    def start(self, once=False):
        if self.running or self.recording or self.cap_hotkey:
            return
        if _u is None:
            self.warn("โหมดนี้ใช้ได้เฉพาะ Windows")
            return
        if not self.steps:
            self.warn("ยังไม่มีขั้นตอน · กด ● อัดขั้นตอน แล้วคลิกจริงในเกมก่อน")
            return
        ok, msg = self.resolve_steps()
        if not ok:
            self.warn(msg)
            return
        cfg = {"interval": self.num(self.v_interval, 100), "jitter": self.num(self.v_jitter, 0),
               "repeat": 1 if once else self.num(self.v_repeat, 0), "cmode": self.v_cmode.get(),
               "steps": [dict(s) for s in self.steps]}
        self.save_cfg()
        self.rounds = self.clicks = 0
        self.stat["rounds"].config(text="0")
        self.stat["clicks"].config(text="0")
        self.stat["time"].config(text="0:00")
        self.t0 = time.time()
        self.stop_evt.clear()
        self.running = True
        self.set_running_ui(True)
        self.log("เริ่มคลิก · %d ขั้นตอน · %s" % (len(self.steps), "หลังวินโดว์" if cfg["cmode"] == "bg" else "เมาส์จริง"), "ok")
        threading.Thread(target=self.run_loop, args=(cfg,), daemon=True).start()

    def stop(self):
        if self.running:
            self.stop_evt.set()

    def run_loop(self, cfg):
        bg = cfg["cmode"] == "bg"
        steps, rounds, clicks = cfg["steps"], 0, 0
        reason = "หยุดแล้ว"
        try:
            while not self.stop_evt.is_set():
                for st in steps:
                    if st["delay"] and self.stop_evt.wait(st["delay"] / 1000.0):
                        break
                    if self.stop_evt.is_set():
                        break
                    if not _u.IsWindow(st["hwnd"] if bg else st["top"]):
                        self.q.put(("warn", "หน้าต่างเป้าหมายถูกปิดแล้ว"))
                        self.stop_evt.set()
                        reason = "หยุด: หน้าต่างเป้าหมายถูกปิด"
                        break
                    (_bg_click if bg else _cursor_click)(st)
                    clicks += 1
                if self.stop_evt.is_set():
                    break
                rounds += 1
                self.q.put(("count", (rounds, clicks)))
                if cfg["repeat"] and rounds >= cfg["repeat"]:
                    reason = "ครบ %d รอบแล้ว" % rounds
                    break
                j = cfg["jitter"]
                delay = cfg["interval"] + (random.randint(-j, j) if j else 0)
                self.stop_evt.wait(max(1, delay) / 1000.0)
            self.q.put(("count", (rounds, clicks)))
        except Exception as e:
            log_error("clicker.run_loop")
            reason = "หยุด: เกิดข้อผิดพลาด %s" % e
        finally:
            self.q.put(("done", "%s · %d รอบ · %d คลิก" % (reason, rounds, clicks)))

    # ------------------------------------------------------------ ปิด / กลับไปเลือกโหมด
    def back_to_launcher(self):
        if self.running or self.recording:
            self.warn("กำลังทำงานอยู่ กดหยุดก่อนแล้วค่อยกลับไปเปลี่ยนโหมด")
            return
        try:
            self.save_cfg()
            restart_app("--launcher")
        except Exception as e:
            messagebox.showerror(APP_NAME, f"กลับไปหน้า Launcher ไม่ได้: {e}", parent=self)
            return
        self.on_close()

    def on_close(self):
        self.stop_evt.set()
        self.quit_evt.set()
        try:
            self.save_cfg()
        except Exception:
            pass
        try:
            self.destroy()
        except Exception:
            pass



LAUNCH_MODE = [None]   # โหมดที่ผู้ใช้เลือกจากหน้า Launcher (App อ่านค่านี้ตอนสร้าง)


def launcher_skipped():
    if "--launcher" in sys.argv[1:]:   # กลับมาจากปุ่ม "เปลี่ยนโหมด" ในโปรแกรม -> ต้องแสดงเสมอ
        return False
    try:
        if ctypes.windll.user32.GetKeyState(0x10) & 0x8000:   # กด Shift ค้างตอนเปิด = บังคับให้แสดงหน้านี้
            return False
    except Exception:
        pass
    return store_has("launcher_skip", "launcher_skip.txt")


def hexpts(cx, cy, r):
    """จุดมุมของหกเหลี่ยมแบบยอดชี้ขึ้น (คืนลิสต์แบน [x1,y1,x2,y2,...])"""
    out = []
    for i in range(6):
        a = math.radians(60 * i - 30)
        out += [cx + r * math.cos(a), cy + r * math.sin(a)]
    return out


class Launcher(tk.Tk):
    W, H = 800, 530
    GOLD, GOLD_HI, GOLD_DK = "#FFB81F", "#FFD060", "#C98A00"
    BG_TOP, BG_BOT, PANEL, EDGE = "#0D0905", "#2C1E0B", "#16100A", "#3B3220"
    TXT, MUT, DIM = "#F7ECD3", "#A99A7B", "#6F644C"
    ST_COL = {"ok": "#5BD68B", "warn": "#FFC042", "bad": "#FF7359", "new": "#6DB3FF", "skip": "#8F8366"}
    ST_ICON = {"ok": "✓", "warn": "!", "bad": "✕", "new": "↑", "skip": "–"}
    STEPS = [
        ("cfg", "การตั้งค่าของคุณ"),
        ("ocr", "ตัวอ่านค่าจากหน้าจอ (Tesseract OCR)"),
        ("w32", "โหมดหลังวินโดว์ (pywin32)"),
        ("adm", "สิทธิ์ผู้ดูแลระบบ (Administrator)"),
        ("upd", "ตรวจสอบเวอร์ชันใหม่"),
    ]
    BEE_X, BEE_Y = 168, 196          # จุดกึ่งกลางผึ้ง (ฝั่งซ้าย)
    X0, X1 = 364, 742                # ขอบซ้าย/ขวาของเนื้อหาในการ์ดขวา

    # ------------------------------------------------------------ สร้างหน้าต่าง
    def __init__(self):
        super().__init__()
        try:
            SC[0] = max(1.0, min(2.5, self.winfo_fpixels("1i") / 96.0))
        except Exception:
            SC[0] = 1.0
        self.alive, self.go, self.closing, self._alpha = True, False, None, -1.0
        self.title(APP_NAME)
        self.w, self.h = px(self.W), px(self.H)
        self.x0, self.x1 = px(self.X0), px(self.X1)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{self.w}x{self.h}+{max(0, (sw - self.w) // 2)}+{max(0, (sh - self.h) // 2 - px(20))}")
        self.configure(bg=self.BG_TOP)
        self.overrideredirect(True)
        try:
            self.attributes("-alpha", 0.0)
        except Exception:
            pass
        try:
            ico = res_path(ICO_NAME)
            if ico and os.name == "nt":
                self.iconbitmap(ico)
        except Exception:
            pass
        fams = set(tkfont.families(self))
        self.fam = next((f for f in ("Leelawadee UI", "Segoe UI", "Tahoma") if f in fams), "TkDefaultFont")
        self.emoji = "Segoe UI Emoji" if "Segoe UI Emoji" in fams else self.fam

        self.rows = {k: {"state": "pending", "detail": "รอตรวจสอบ"} for k, _ in self.STEPS}
        self.q = queue.Queue()
        self.prog, self.target, self.n_done, self.ready = 0.0, 0.0, 0, False
        self.mode_key, self.hover, self.drag, self.spin = None, None, None, {}
        self.user_pick, self._chip_sig, self._last_drag = False, None, 0.0
        self.skip = store_has("launcher_skip", "launcher_skip.txt")
        self.rects = {}
        self.t0 = time.perf_counter()

        frames, self.bee_delay = load_gif(res_path(GIF_NAME), 300)
        size = px(214)
        self.bee = [ImageTk.PhotoImage(f.resize((size, size), LANCZOS), master=self) for f in frames]   # ผูกกับหน้าต่างนี้เท่านั้น

        self.cv = tk.Canvas(self, width=self.w, height=self.h, bg=self.BG_TOP, highlightthickness=0, bd=0)
        self.cv.pack()
        self.build()
        self.cv.bind("<Motion>", self.on_move)
        self.cv.bind("<Button-1>", self.on_press)
        self.cv.bind("<B1-Motion>", self.on_drag)
        self.cv.bind("<ButtonRelease-1>", lambda e: setattr(self, "drag", None))
        self.bind("<Return>", lambda e: self.enter())
        self.bind("<Escape>", lambda e: self.finish(False))
        self.protocol("WM_DELETE_WINDOW", lambda: self.finish(False))
        try:   # มุมโค้งมนบน Windows 11
            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id()) or self.winfo_id()
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(ctypes.c_int(2)), 4)
        except Exception:
            pass
        threading.Thread(target=self._worker, daemon=True).start()
        self.after(20, lambda: show_in_taskbar(self))   # หน้าต่างไร้ขอบ -> บังคับให้มีปุ่มบน taskbar
        self.after(250, self.focus_force)
        self.after(16, self.tick)

    # ------------------------------------------------------------ ตัวช่วยวาด
    def grad(self, y):
        return mixc(self.BG_TOP, self.BG_BOT, max(0.0, min(1.0, y / float(self.h))))

    def font(self, size, bold=False, fam=None):
        return (fam or self.fam, size, "bold") if bold else (fam or self.fam, size)

    def build(self):
        cv, w, h = self.cv, self.w, self.h
        # พื้นหลังไล่เฉด
        step = max(2, px(3))
        for y in range(0, h, step):
            cv.create_rectangle(0, y, w, y + step, fill=self.grad(y), outline="")
        # รังผึ้ง
        r = px(27)
        dx, dy = math.sqrt(3) * r, 1.5 * r
        self.cells = []
        row = 0
        y = -r * 0.3
        while y < h + r:
            x = -dx / 2 + (dx / 2 if row % 2 else 0)
            while x < w + dx:
                self.cells.append((x, y))
                cv.create_polygon(hexpts(x, y, r * 0.93), fill="", outline=mixc(self.grad(y), self.GOLD, .075))
                x += dx
            y += dy
            row += 1
        # หกเหลี่ยมที่เรืองแสงสลับกัน (เลือกเฉพาะที่อยู่นอกการ์ดขวา)
        free = [c for c in self.cells if c[0] < px(326) or c[0] > px(778) or c[1] < px(30) or c[1] > px(510)]
        rnd = random.Random(7)
        self.glow = []
        for (cx, cy) in rnd.sample(free, min(16, len(free))):
            it = cv.create_polygon(hexpts(cx, cy, r * 0.93), fill="", outline="")
            self.glow.append((it, cx, cy, rnd.uniform(0, 6.28), rnd.uniform(.5, 1.1)))
        # ฮาโลรอบผึ้ง
        bx, by = px(self.BEE_X), px(self.BEE_Y)
        for k in range(12, 0, -1):
            rad = px(46 + k * 13)
            cv.create_oval(bx - rad, by - rad, bx + rad, by + rad,
                           fill=mixc(self.grad(by), "#7A5410", ((12 - k) / 12.0) ** 2 * .55), outline="")
        self.shadow = cv.create_oval(0, 0, 1, 1, fill=mixc(self.grad(by), "#000000", .45), outline="")
        self.bee_item = cv.create_image(bx, by, image=self.bee[0] if self.bee else "") if self.bee else None
        if not self.bee:   # ไม่มีไฟล์ GIF -> วาดหกเหลี่ยมทองแทน
            cv.create_polygon(hexpts(bx, by, px(78)), fill=self.GOLD, outline=self.GOLD_HI, width=px(3))
            cv.create_text(bx, by, text="🐝", font=(self.emoji, 44))
        # ประกายลอยขึ้น
        rnd2 = random.Random(3)
        self.sparks = [dict(x=bx + rnd2.uniform(-px(105), px(105)), y0=by + px(95), sp=rnd2.uniform(.12, .26),
                            ph=rnd2.random(), r=rnd2.uniform(px(1.6), px(3.2)), sw=rnd2.uniform(px(6), px(16)),
                            it=cv.create_oval(0, 0, 1, 1, fill="", outline="")) for _ in range(10)]
        # ข้อความฝั่งซ้าย
        cv.create_text(bx, px(322), text="สุ่ม Reset อัตโนมัติ", font=self.font(12, True), fill=self.TXT)
        cv.create_text(bx, px(346), text="แล้วหยุดเมื่อได้ค่าที่ต้องการ", font=self.font(10), fill=self.MUT)
        self.draw_chips()
        rr(cv, bx - px(40), px(482), bx + px(40), px(502), px(10), fill=mixc(self.grad(px(492)), self.GOLD, .12), outline=self.GOLD_DK)
        cv.create_text(bx, px(492), text="v" + APP_VERSION, font=self.font(9, True), fill=self.GOLD)

        # การ์ดขวา
        rr(cv, px(330), px(34), px(772), px(506), px(18), fill=self.PANEL, outline=self.EDGE)
        cv.create_text(self.x0, px(64), text="H I V E   C O N S O L E", font=self.font(9, True), fill=self.GOLD_DK, anchor="w")
        f = tkfont.Font(root=self, family=self.fam, size=34, weight="bold")
        tx, ty = self.x0, px(100)
        cv.create_text(tx + px(2), ty + px(3), text="Bee", font=f, fill="#5A3F0C", anchor="w")
        cv.create_text(tx, ty, text="Bee", font=f, fill=self.GOLD, anchor="w")
        wb = f.measure("Bee")
        cv.create_text(tx + wb + px(2), ty + px(3), text="Happy", font=f, fill="#2A1E0E", anchor="w")
        cv.create_text(tx + wb, ty, text="Happy", font=f, fill=self.TXT, anchor="w")
        cv.create_text(self.x0, px(140), text="ศูนย์ควบคุมการสุ่มอัตโนมัติ · กำลังเตรียมความพร้อมให้คุณ", font=self.font(10), fill=self.MUT, anchor="w")
        cv.create_rectangle(self.x0, px(162), self.x0 + px(46), px(164), fill=self.GOLD, outline="")
        cv.create_rectangle(self.x0 + px(46), px(162), self.x1, px(163), fill=self.EDGE, outline="")
        self.draw_rows()
        self.draw_status()
        # พิกัดปุ่ม (ใช้ตรวจเมาส์)
        bw, bh, by0 = px(236), px(46), px(420)
        self.rects.update({
            "go": (self.x0, by0, self.x0 + bw, by0 + bh),
            "quit": (self.x0 + bw + px(14), by0, self.x0 + bw + px(14) + px(100), by0 + bh),
            "skip": (self.x0, px(478), self.x1, px(498)),
            "x": (w - px(40), px(4), w - px(6), px(30)),
        })

    def draw_chips(self):
        cv = self.cv
        cv.delete("chip")
        n = len(LAUNCH_ORDER)
        gap, cx0, cy = px(min(54, 250.0 / max(1, n - 1))), px(self.BEE_X), px(410)
        cx0 -= gap * (n - 1) / 2.0
        cv.create_text(px(self.BEE_X), px(378), text="เลือกโหมดที่จะใช้งาน", font=self.font(9, True), fill=self.GOLD_DK, tags="chip")
        shown = self.hover[5:] if (self.hover or "").startswith("chip:") else self.mode_key
        for i, k in enumerate(LAUNCH_ORDER):
            cx, sel, hov = cx0 + gap * i, (k == self.mode_key), (self.hover == "chip:" + k)
            self.rects["chip:" + k] = (cx - px(25), cy - px(27), cx + px(25), cy + px(27))
            cv.create_polygon(hexpts(cx, cy, px(25 if (sel or hov) else 21)), tags="chip",
                              fill=self.GOLD if sel else (mixc(self.grad(cy), self.GOLD, .22) if hov else "#1B140B"),
                              outline=self.GOLD_HI if sel else (self.GOLD if hov else self.EDGE), width=px(2) if (sel or hov) else 1)
            cv.create_text(cx, cy, text=PROFILES[k]["icon"], font=(self.emoji, 14 if sel else 13), tags="chip",
                           fill="#2A1A00" if sel else (self.GOLD_HI if hov else self.MUT))
        if shown in PROFILES:
            cv.create_text(px(self.BEE_X), px(443), text=PROFILES[shown]["name"] + ("  ✓" if shown == self.mode_key else ""),
                           font=self.font(10, True), fill=self.GOLD, tags="chip")
            cv.create_text(px(self.BEE_X), px(459), text=PROFILES[shown]["sub"], font=self.font(8), fill=self.MUT, tags="chip")
        else:
            cv.create_text(px(self.BEE_X), px(443), text="กำลังโหลด…", font=self.font(9), fill=self.MUT, tags="chip")

    def draw_rows(self):
        cv = self.cv
        cv.delete("row")
        self.spin = {}
        for i, (key, label) in enumerate(self.STEPS):
            y = px(190 + i * 37)
            st, det = self.rows[key]["state"], self.rows[key]["detail"]
            cx, rad = self.x0 + px(12), px(11)
            if st == "run":
                cv.create_oval(cx - rad, y - rad, cx + rad, y + rad, outline=self.EDGE, width=px(3), tags="row")
                self.spin[key] = cv.create_arc(cx - rad, y - rad, cx + rad, y + rad, start=0, extent=110, style="arc",
                                               outline=self.GOLD, width=px(3), tags="row")
            elif st == "pending":
                cv.create_oval(cx - rad, y - rad, cx + rad, y + rad, outline=self.DIM, width=1, tags="row")
            else:
                col = self.ST_COL[st]
                cv.create_oval(cx - rad, y - rad, cx + rad, y + rad, fill=mixc(self.PANEL, col, .22), outline=col, width=px(2), tags="row")
                cv.create_text(cx, y - 1, text=self.ST_ICON[st], font=self.font(10, True), fill=col, tags="row")
            cv.create_text(self.x0 + px(36), y - px(9), text=label, anchor="w", font=self.font(11, True), tags="row",
                           fill=self.MUT if st == "pending" else self.TXT)
            cv.create_text(self.x0 + px(36), y + px(11), text=det, anchor="w", font=self.font(9), tags="row",
                           fill=self.ST_COL[st] if st in ("warn", "bad", "new") else self.MUT)

    def draw_status(self):
        cv = self.cv
        cv.delete("status")
        if not self.ready:
            txt, col = f"กำลังตรวจสอบระบบ…  ({self.n_done}/{len(self.STEPS)})", self.MUT
        else:
            n = sum(1 for r in self.rows.values() if r["state"] in ("warn", "bad"))
            txt, col = ("ทุกอย่างพร้อมใช้งานแล้ว", self.ST_COL["ok"]) if not n else (f"พร้อมเริ่ม · มี {n} รายการที่ควรตรวจสอบ", self.ST_COL["warn"])
        cv.create_text(self.x0, px(398), text=txt, anchor="w", font=self.font(9), fill=col, tags="status")

    def draw_ui(self, t):
        """ปุ่ม / ช่องติ๊ก / ปุ่มปิด (วาดใหม่ทุกเฟรม เพื่อให้ปุ่มเริ่มมีแสงเต้นเมื่อพร้อม)"""
        cv = self.cv
        cv.delete("ui")
        x1, y1, x2, y2 = self.rects["go"]
        hov = self.hover == "go" and self.ready
        pulse = (math.sin(t * 3.2) + 1) / 2
        if self.ready:
            g = px(2 + 4 * pulse)
            rr(cv, x1 - g, y1 - g, x2 + g, y2 + g, px(14) + g, fill=mixc(self.PANEL, self.GOLD, .10 + .16 * pulse), outline="", tags="ui")
        rr(cv, x1, y1, x2, y2, px(12), tags="ui", outline=self.GOLD_HI if self.ready else self.EDGE,
           fill=(self.GOLD_HI if hov else self.GOLD) if self.ready else "#241A0D")
        cv.create_text((x1 + x2) / 2, (y1 + y2) / 2, tags="ui", font=self.font(12, True),
                       text="เข้าสู่โปรแกรม   ▶" if self.ready else "กำลังตรวจสอบ…",
                       fill="#2A1A00" if self.ready else self.DIM)
        x1, y1, x2, y2 = self.rects["quit"]
        hq = self.hover == "quit"
        rr(cv, x1, y1, x2, y2, px(12), tags="ui", fill=mixc(self.PANEL, "#FF7359", .16) if hq else self.PANEL,
           outline="#FF7359" if hq else self.EDGE)
        cv.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="ออก", font=self.font(11), tags="ui", fill="#FF9C86" if hq else self.MUT)
        x1, y1, x2, y2 = self.rects["skip"]
        bx, cy = x1 + px(9), (y1 + y2) / 2
        rr(cv, bx - px(9), cy - px(9), bx + px(9), cy + px(9), px(4), tags="ui",
           fill=self.GOLD if self.skip else self.PANEL, outline=self.GOLD if (self.skip or self.hover == "skip") else self.DIM)
        if self.skip:
            cv.create_text(bx, cy - 1, text="✓", font=self.font(9, True), fill="#2A1A00", tags="ui")
        cv.create_text(bx + px(20), cy, anchor="w", font=self.font(9), tags="ui", fill=self.TXT if self.hover == "skip" else self.MUT,
                       text="ไม่ต้องแสดงหน้านี้อีก   (กด Shift ค้างตอนเปิดโปรแกรมเพื่อเรียกกลับมา)")
        x1, y1, x2, y2 = self.rects["x"]
        cv.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="✕", font=self.font(11), tags="ui",
                       fill="#FF7359" if self.hover == "x" else self.DIM)

    # ------------------------------------------------------------ ตรวจความพร้อมระบบ (เธรดแยก ไม่แตะ Tk)
    def _worker(self):
        def f_cfg():
            cfg = load_config()
            k = read_last_mode() or cfg.get("profile")
            if k in PROFILES and not self.user_pick:   # ถ้าผู้ใช้เลือกเองแล้ว ไม่ทับ
                self.mode_key = k
            self.tess_custom = cfg.get("common", {}).get("tesseract_path", "")
            return "ok", "โหลดแล้ว · โหมดล่าสุด " + (PROFILES[k]["name"] if k in PROFILES else "Jade Luna")

        def f_ocr():
            if find_tesseract(getattr(self, "tess_custom", "")):
                return "ok", "พบ Tesseract · พร้อมอ่านค่าจากหน้าจอเกม"
            return "warn", "ไม่พบ · เลือกไฟล์ tesseract.exe ได้ในแท็บ ① ภายหลัง"

        def f_w32():
            if HAS_WIN32:
                return "ok", "พร้อมใช้งาน · คลิกหลังวินโดว์ได้"
            return "warn", "ไม่พบ · ติดตั้ง pywin32 เพื่อใช้โหมดหลังวินโดว์"

        def f_adm():
            if is_admin():
                return "ok", "รันด้วยสิทธิ์สูงสุดแล้ว · ส่งคลิกเข้าเกมได้"
            return "warn", "ไม่ใช่ Administrator · ถ้าเกมรันแบบ Admin อาจคลิกไม่เข้า"

        def f_upd():
            if not (UPDATE_URL and getattr(sys, "frozen", False)):
                return "skip", "ข้ามไว้ก่อน (รันจากสคริปต์)"
            try:
                info = fetch_update_info(timeout=4)
            except Exception:
                return "skip", "เชื่อมต่อเซิร์ฟเวอร์ไม่ได้ · ข้ามไปก่อน"
            if info:
                return "new", f"มีเวอร์ชัน {info.get('version', '')} · จะแจ้งให้อัปเดตในโปรแกรม"
            return "ok", "คุณใช้เวอร์ชันล่าสุดแล้ว"

        fns = {"cfg": f_cfg, "ocr": f_ocr, "w32": f_w32, "adm": f_adm, "upd": f_upd}
        for key, _ in self.STEPS:
            self.q.put((key, "run", "กำลังตรวจสอบ…"))
            t = time.time()
            try:
                st, det = fns[key]()
            except Exception as ex:
                st, det = "warn", "ตรวจไม่สำเร็จ: " + str(ex)[:40]
            if time.time() - t < .45:   # หน่วงนิดหน่อยให้เห็นแอนิเมชัน
                time.sleep(.45 - (time.time() - t))
            self.q.put((key, st, det))
        time.sleep(.25)
        self.q.put(("__done__", "", ""))

    def poll(self):
        changed = False
        while True:
            try:
                key, st, det = self.q.get_nowait()
            except queue.Empty:
                break
            if key == "__done__":
                self.ready, self.target = True, 1.0
                self.draw_status()
                continue
            self.rows[key]["state"] = st
            if det:
                self.rows[key]["detail"] = det
            if st != "run":
                self.n_done += 1
                self.target = self.n_done / float(len(self.STEPS))
            changed = True
        if changed:
            self.draw_rows()
            self.draw_chips()
            self.draw_status()

    # ------------------------------------------------------------ แอนิเมชันหลัก
    def tick(self):
        if not self.alive:
            return
        now = time.perf_counter()
        t = now - self.t0
        if self.closing is not None:
            a = 1.0 - (now - self.closing) / 0.22
            if a <= 0:
                self.shutdown()
                return
        else:
            a = min(1.0, t / 0.45)
        if abs(a - self._alpha) > 0.004:
            self._alpha = a
            try:
                self.attributes("-alpha", max(0.0, min(1.0, a)))
            except Exception:
                pass
        self.poll()
        if self.drag:   # ระหว่างลากหน้าต่าง หยุดแอนิเมชันชั่วคราว เพื่อให้ลากลื่น ไม่หน่วง
            self.after(33, self.tick)
            return
        sig = (self.mode_key, self.hover if (self.hover or "").startswith("chip:") else None)
        if sig != self._chip_sig:
            self._chip_sig = sig
            self.draw_chips()
        cv = self.cv
        bx, by = px(self.BEE_X), px(self.BEE_Y)
        # ผึ้งลอย + เงา
        bob = math.sin(t * 2.1)
        if self.bee_item is not None:
            cv.itemconfig(self.bee_item, image=self.bee[int(t * 1000 / max(40, self.bee_delay)) % len(self.bee)])
            cv.coords(self.bee_item, bx, by + bob * px(7))
        sw, sy = px(62) - bob * px(7), by + px(104)
        cv.coords(self.shadow, bx - sw, sy - px(6), bx + sw, sy + px(6))
        # รังผึ้งเรืองแสง
        for it, cx, cy, ph, sp in self.glow:
            k = max(0.0, math.sin(t * sp + ph)) ** 3
            base = self.grad(cy)
            cv.itemconfig(it, fill=mixc(base, self.GOLD_DK, .5 * k) if k > .02 else "", outline=mixc(base, self.GOLD, .075 + .55 * k))
        # ประกาย
        for s in self.sparks:
            fr = (t * s["sp"] + s["ph"]) % 1.0
            x, y = s["x"] + math.sin(fr * 6.28 + s["ph"] * 9) * s["sw"], s["y0"] - fr * px(210)
            col = mixc(self.grad(y), self.GOLD_HI, math.sin(math.pi * fr) * .9)
            cv.coords(s["it"], x - s["r"], y - s["r"], x + s["r"], y + s["r"])
            cv.itemconfig(s["it"], fill=col)
        # วงหมุนของขั้นตอนที่กำลังตรวจ
        for it in self.spin.values():
            cv.itemconfig(it, start=(-t * 330) % 360)
        # แถบความคืบหน้า
        self.prog += (self.target - self.prog) * 0.14
        if abs(self.target - self.prog) < .002:
            self.prog = self.target
        cv.delete("bar")
        by_, bh = px(374), px(6)
        rr(cv, self.x0, by_, self.x1, by_ + bh, bh / 2.0, fill="#2A2012", outline="", tags="bar")
        fw = (self.x1 - self.x0) * self.prog
        if fw > 1:
            rr(cv, self.x0, by_, self.x0 + max(fw, bh), by_ + bh, bh / 2.0, fill=self.GOLD, outline="", tags="bar")
            cv.create_oval(self.x0 + fw - px(5), by_ - px(2), self.x0 + fw + px(5), by_ + bh + px(2), fill=self.GOLD_HI, outline="", tags="bar")
        cv.create_text(self.x1, px(398), text=f"{int(self.prog * 100)}%", anchor="e", font=self.font(9, True), fill=self.GOLD, tags="bar")
        self.draw_ui(t)
        self.after(33, self.tick)

    # ------------------------------------------------------------ เมาส์ / คีย์บอร์ด
    def hit(self, x, y):
        for k, (x1, y1, x2, y2) in self.rects.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                return k
        return None

    def on_move(self, e):
        k = self.hit(e.x, e.y)
        self.hover = k
        self.cv.config(cursor="hand2" if k and (k != "go" or self.ready) else "")

    def on_press(self, e):
        k = self.hit(e.x, e.y)
        if k and k.startswith("chip:"):
            self.mode_key, self.user_pick = k[5:], True
        elif k == "go":
            self.enter()
        elif k in ("quit", "x"):
            self.finish(False)
        elif k == "skip":
            self.skip = not self.skip
        else:
            self.drag = (e.x_root - self.winfo_x(), e.y_root - self.winfo_y())

    def on_drag(self, e):
        if self.drag:
            now = time.perf_counter()
            if now - self._last_drag < 0.012:   # ไม่ย้ายถี่เกินไป (ลดภาระ Windows)
                return
            self._last_drag = now
            self.geometry(f"+{e.x_root - self.drag[0]}+{e.y_root - self.drag[1]}")

    def enter(self):
        if self.ready:
            LAUNCH_MODE[0] = self.mode_key
            write_last_mode(self.mode_key)
            self.finish(True)

    def finish(self, go):
        if self.closing is None:
            self.go, self.closing = go, time.perf_counter()

    def shutdown(self):
        """ปิดหน้า Launcher ให้หมดจดก่อนสร้างหน้าหลัก"""
        self.alive = False
        if self.go:
            try:
                if self.skip:
                    store_set("launcher_skip", "1")
                else:
                    store_del("launcher_skip")
            except Exception:
                pass
        try:
            self.cv.delete("all")
        except Exception:
            pass
        self.bee = []
        self.destroy()


def run_launcher():
    """แสดง Launcher แล้วคืน True ถ้าผู้ใช้กดเข้าโปรแกรม (ถ้า Launcher พังเอง จะข้ามไปเปิดหน้าหลักเลย)"""
    if launcher_skipped():
        return True
    try:
        ln = Launcher()
    except Exception:
        log_error("Launcher()")
        try:
            tk._default_root.destroy()
        except Exception:
            pass
        return True
    try:
        ln.mainloop()
    except Exception:
        log_error("Launcher.mainloop")
        return True
    go = ln.go
    del ln
    import gc
    gc.collect()
    return go


def main():
    if not run_launcher():   # หน้า Launcher: ตรวจความพร้อม -> กด "เข้าสู่โปรแกรม" (ปิด/Esc = ออกเลย)
        return
    try:
        app = ClickerApp() if (LAUNCH_MODE[0] or read_last_mode()) == CLICKER_KEY else App()
    except Exception as ex:
        log_error("App()")
        try:
            tk._default_root.destroy()
        except Exception:
            pass
        fatal_box("เปิดโปรแกรมไม่สำเร็จ: %s\n\nบันทึกรายละเอียดไว้ที่\n%s" % (ex, ERROR_LOG))
        return
    app.mainloop()


if __name__ == "__main__":
    main()
