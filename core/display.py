import json
import os
import shutil
import sys
import time

from pystyle import Colors, Colorate

from core.paginated_ui import PaginatedUI
from core.themes import INSOMNIA_ASCII, THEMES


class Theme:
    @staticmethod
    def get_colors():
        return THEMES.get(get_config().get("theme", "blue"), THEMES["blue"])

    @staticmethod
    def get_matrix_color():
        return Theme.get_colors()["head"]


class System:
    @staticmethod
    def Title(title):
        try:
            os.system(f"title {title}")
        except Exception:
            pass


def get_config():
    config_path = os.path.join("core", "config.json")
    try:
        with open(config_path, "r", encoding="utf-8") as config_file:
            data = json.load(config_file)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def clr():
    os.system("cls" if os.name == "nt" else "clear")


def init_os():
    System.Title("Insomnia Multitool")
    try:
        os.system("color")
    except Exception:
        pass


def get_inpt(prompt=""):
    colors = Theme.get_colors()
    return input(Colorate.Horizontal(colors["inp"], prompt))


def menu_opts(items):
    colors = Theme.get_colors()
    for key, label in items.items():
        print(
            Colorate.Horizontal(colors["num"], f"  [{key}] ")
            + Colorate.Horizontal(colors["txt"], label)
        )


def print_banner():
    colors = Theme.get_colors()
    terminal_width = shutil.get_terminal_size().columns
    clr()
    print()
    for line in INSOMNIA_ASCII:
        print(Colorate.Horizontal(colors["banner"], line.center(terminal_width)))
    print(Colorate.Horizontal(colors["sub"], "~ Present Day, Present Time ~".center(terminal_width)))
    print()


def boot_anim():
    print_banner()
    time.sleep(0.15)


def matrix_effect(duration=1, color=None):
    color = color or Theme.get_colors()["head"]
    end = time.monotonic() + max(0, duration)
    while time.monotonic() < end:
        print(Colorate.Horizontal(color, "010110101001"), end="", flush=True)
        time.sleep(0.02)
    print()


__all__ = [
    "Colors",
    "Colorate",
    "PaginatedUI",
    "System",
    "Theme",
    "boot_anim",
    "clr",
    "get_config",
    "get_inpt",
    "init_os",
    "matrix_effect",
    "menu_opts",
    "print_banner",
]
