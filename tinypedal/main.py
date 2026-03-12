#  TinyPedal is an open-source overlay application for racing simulation.
#  Copyright (C) 2022-2026 TinyPedal developers, see contributors.md file
#
#  This file is part of TinyPedal.
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""
Launcher (Modernized for Python 3.14+ and PySide6)
"""

import io
import logging
import os
import sys

import psutil
# Updated imports to PySide6
from PySide6.QtCore import QCoreApplication, QLocale, Qt
from PySide6.QtGui import QFont, QGuiApplication, QIcon, QPixmapCache
from PySide6.QtWidgets import QApplication, QMessageBox

from . import version_check
from .const_app import (
    APP_NAME,
    PLATFORM,
    VERSION,
)
from .const_file import ConfigType, ImageFile, LogFile
from .log_handler import set_logging_level
from .setting import cfg

logger = logging.getLogger(__package__)
log_stream = io.StringIO()


def save_pid_file():
    """Save PID info to file"""
    with open(f"{cfg.path.config}{LogFile.PID}", "w", encoding="utf-8") as f:
        current_pid = os.getpid()
        pid_create_time = psutil.Process(current_pid).create_time()
        pid_str = f"{current_pid},{pid_create_time}"
        f.write(pid_str)


def is_pid_exist() -> bool:
    """Check and verify PID existence"""
    try:
        with open(f"{cfg.path.config}{LogFile.PID}", "r", encoding="utf-8") as f:
            pid_read = f.readline()
        pid = pid_read.split(",")
        pid_last = int(pid[0])
        pid_last_create_time = pid[1]
        if psutil.pid_exists(pid_last):
            if str(psutil.Process(pid_last).create_time()) == pid_last_create_time:
                return True
    except (ProcessLookupError, psutil.NoSuchProcess, ValueError, IndexError, FileNotFoundError):
        logger.info("PID not found or invalid")
    return False


def single_instance_check(is_single_instance: bool):
    """Single instance check"""
    if not is_single_instance:
        logger.info("Single instance mode: OFF")
        return
    logger.info("Single instance mode: ON")
    if os.getenv("TINYPEDAL_RESTART") == "TRUE":
        os.environ.pop("TINYPEDAL_RESTART", None)
        save_pid_file()
        return
    if not is_pid_exist():
        save_pid_file()
        return
    warning_text = (
        "TinyPedal is already running.\n\n"
        "Only one TinyPedal may be run at a time.\n"
        "Check system tray for hidden icon."
    )
    logger.warning(warning_text)
    QMessageBox.warning(None, f"{APP_NAME} v{VERSION}", warning_text)
    sys.exit()


def get_version():
    """Get version info"""
    logger.info("TinyPedal: %s", VERSION)
    logger.info("Python: %s", version_check.python())
    logger.info("Qt: %s", version_check.qt())
    logger.info("PySide: %s", version_check.pyside())
    logger.info("psutil: %s", version_check.psutil())


def init_gui() -> QApplication:
    """Initialize Qt Gui"""
    loc = QLocale(QLocale.C)
    loc.setNumberOptions(QLocale.NumberOption.RejectGroupSeparator)
    QLocale.setDefault(loc)
    
    # High DPI scaling is enabled by default in Qt 6
    QApplication.setStyle("Fusion")
    root = QApplication(sys.argv)
    root.setQuitOnLastWindowClosed(False)
    root.setApplicationName(APP_NAME)
    root.setWindowIcon(QIcon(ImageFile.APP_ICON))
    
    if not PLATFORM.WINDOWS:
        root.setDesktopFileName("TinyPedal-overlay")
        
    font = root.font()
    font.setFamily("sans-serif")
    font.setPointSize(10)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    root.setFont(font)
    
    QPixmapCache.setCacheLimit(0)
    logger.info("Screen pixel ratio: %s", root.devicePixelRatio())
    logger.info("Platform plugin: %s", root.platformName())
    return root


def unset_environment():
    """Clear any previous environment variable"""
    os.environ.pop("QT_QPA_PLATFORM", None)
    os.environ.pop("QT_ENABLE_HIGHDPI_SCALING", None)
    os.environ.pop("QT_MEDIA_BACKEND", None)


def set_environment():
    """Set environment before starting GUI for PySide6"""
    if PLATFORM.WINDOWS:
        # Use freetype to match system dark-mode and optimize memory in PySide6
        os.environ["QT_QPA_PLATFORM"] = "windows:darkmode=2:fontengine=freetype"
        os.environ["QT_MEDIA_BACKEND"] = "windows"
    else:
        if cfg.compatibility["enable_x11_platform_plugin_override"]:
            os.environ["QT_QPA_PLATFORM"] = "xcb"

    if cfg.application["enable_high_dpi_scaling"]:
        logger.info("High DPI scaling: ON (Qt6 Default)")
    else:
        os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
        logger.info("High DPI scaling: OFF")


def start_app(cli_args):
    """Init main window"""
    unset_environment()
    set_logging_level(logger, cfg.path.config, LogFile.APP_LOG, log_stream, cli_args.log_level)
    get_version()
    cfg.load_global()
    cfg.save(cfg_type=ConfigType.CONFIG)
    cfg.save(cfg_type=ConfigType.SHORTCUTS)
    set_environment()
    root = init_gui()
    single_instance_check(cli_args.single_instance)
    from . import loader
    loader.start()
    sys.exit(root.exec())  # PySide6 uses .exec() instead of .exec_()