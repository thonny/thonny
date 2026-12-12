"""Track the origin of fonts created through tkinter after startup."""

import tkinter as tk
import tkinter.font as tk_font
from contextlib import contextmanager
from logging import getLogger

import thonny

_original_init = tk_font.Font.__init__
_original_copy = tk_font.Font.copy
_original_config = tk_font.Font.config
_original_options = tk.Misc._options
_installed = False
_python_font_call_depth = 0
logger = getLogger(__name__)

_WIDGET_COMMANDS = (
    "button",
    "canvas",
    "checkbutton",
    "entry",
    "label",
    "listbox",
    "menu",
    "menubutton",
    "message",
    "radiobutton",
    "scale",
    "spinbox",
    "text",
    "ttk::button",
    "ttk::checkbutton",
    "ttk::combobox",
    "ttk::entry",
    "ttk::label",
    "ttk::labelframe",
    "ttk::menubutton",
    "ttk::radiobutton",
    "ttk::spinbox",
    "ttk::treeview",
)


def _tracker(font):
    workbench = thonny._workbench
    if workbench is None:
        return None
    tracker = getattr(workbench, "_font_zoom_tracker", None)
    if tracker is not None and font._tk is workbench.tk:
        return tracker
    return None


def _init(self, root=None, font=None, name=None, exists=False, **options):
    global _python_font_call_depth
    _python_font_call_depth += 1
    try:
        _original_init(self, root=root, font=font, name=name, exists=exists, **options)
    finally:
        _python_font_call_depth -= 1
    tracker = _tracker(self)
    if tracker is not None and not exists and not tracker.suspended:
        named_source = isinstance(font, str) and font in self._tk.splitlist(
            self._tk.call("font", "names")
        )
        tracker.created(self, copied=bool(tracker.copy_depth or named_source))


def _copy(self):
    tracker = _tracker(self)
    if tracker is None or tracker.suspended:
        return _original_copy(self)
    tracker.copy_depth += 1
    try:
        return _original_copy(self)
    finally:
        tracker.copy_depth -= 1


def _config(self, **options):
    global _python_font_call_depth
    tracker = _tracker(self)
    if tracker is not None and not tracker.suspended and "size" in options:
        options = tracker.configured(self, options)
    _python_font_call_depth += 1
    try:
        return _original_config(self, **options)
    finally:
        _python_font_call_depth -= 1


def _options(self, cnf, kw=None):
    result = _original_options(self, cnf, kw)
    workbench = thonny._workbench
    tracker = getattr(workbench, "_font_zoom_tracker", None)
    if tracker is None or self.tk is not workbench.tk:
        return result
    result = list(result)
    for index in range(0, len(result), 2):
        if result[index] == "-font":
            result[index + 1] = tracker.inline_font(result[index + 1])
    return tuple(result)


def install_font_tracking():
    global _installed
    if not _installed:
        tk_font.Font.__init__ = _init
        tk_font.Font.copy = _copy
        tk_font.Font.config = _config
        tk_font.Font.configure = _config
        tk.Misc._options = _options
        _installed = True


class FontZoomTracker:
    def __init__(self, workbench):
        self.workbench = workbench
        self.copy_depth = 0
        self.suspended = 0
        self.origins = {}
        self.inline_fonts = {}
        workbench.tk.createcommand("::thonny_font_zoom_trace", self._trace_font_command)
        workbench.tk.call("trace", "add", "execution", "font", "leave", "::thonny_font_zoom_trace")
        workbench.tk.createcommand("::thonny_widget_created", self._trace_widget_creation)
        workbench.tk.createcommand("::thonny_widget_font", self._trace_widget_font)
        workbench.tk.call(
            "proc",
            "::thonny_widget_font_filter",
            "command code result operation",
            "if {$code == 0 && [lindex $command 1] in "
            "{configure config tag itemconfigure itemconfig entryconfigure entryconfig create add} "
            "&& [string first {-font} $command] >= 0} {"
            "::thonny_widget_font $command $code $result $operation}",
        )
        for command in _WIDGET_COMMANDS:
            if workbench.tk.call("info", "commands", command):
                workbench.tk.call(
                    "trace", "add", "execution", command, "leave", "::thonny_widget_created"
                )

    def _trace_widget_creation(self, command, code, result, operation):
        if code != "0" or not result.startswith("."):
            return
        try:
            tk_app = self.workbench.tk
            tk_app.call("trace", "add", "execution", result, "leave", "::thonny_widget_font_filter")
            parts = tk_app.splitlist(command)
            self._apply_inline_option(result, ("configure",), parts[2:])
        except Exception:
            logger.exception("Could not track Tcl widget creation")

    def _trace_widget_font(self, command, code, result, operation):
        if self.suspended:
            return
        try:
            parts = self.workbench.tk.splitlist(command)
            if len(parts) < 2:
                return
            widget, action = parts[:2]
            if action in ("configure", "config"):
                target, options = ("configure",), parts[2:]
            elif action == "tag" and len(parts) >= 4 and parts[2] in ("configure", "config"):
                target, options = ("tag", "configure", parts[3]), parts[4:]
            elif action in ("itemconfigure", "itemconfig", "entryconfigure", "entryconfig"):
                target, options = (action, parts[2]), parts[3:]
            elif action == "create" and len(parts) >= 3 and parts[2] == "text":
                target, options = ("itemconfigure", result), parts[3:]
            elif action == "add":
                target, options = ("entryconfigure", "end"), parts[3:]
            else:
                return
            self._apply_inline_option(widget, target, options)
        except Exception:
            logger.exception("Could not track Tcl widget font")

    def _apply_inline_option(self, widget, target, options):
        for index in range(0, len(options) - 1, 2):
            if options[index] != "-font":
                continue
            font = self.inline_font(options[index + 1])
            if isinstance(font, tk_font.Font):
                with self.suspend():
                    self.workbench.tk.call(widget, *target, "-font", str(font))
            return

    def _trace_font_command(self, command, code, result, operation):
        if code != "0" or self.suspended or _python_font_call_depth:
            return
        try:
            parts = self.workbench.tk.splitlist(command)
            if len(parts) < 2:
                return
            if parts[1] == "create":
                with self.suspend():
                    font = tk_font.nametofont(result, root=self.workbench)
                self.created(font, copied=False)
            elif parts[1] in ("configure", "config") and len(parts) >= 5:
                name = parts[2]
                for index in range(3, len(parts) - 1, 2):
                    if parts[index] == "-size":
                        with self.suspend():
                            font = tk_font.nametofont(name, root=self.workbench)
                        options = self.configured(font, {"size": parts[index + 1]})
                        if str(options["size"]) != parts[index + 1]:
                            with self.suspend():
                                self.workbench.tk.call(
                                    "font", "configure", name, "-size", options["size"]
                                )
                        break
        except Exception:
            logger.exception("Could not track Tcl font command")

    @contextmanager
    def suspend(self):
        self.suspended += 1
        try:
            yield
        finally:
            self.suspended -= 1

    def created(self, font, copied):
        name = str(font)
        if name.endswith("EditorFont") or name.endswith("IOFont"):
            return
        self.origins[name] = copied
        size = font.cget("size")
        factor = self._current_factor()
        base_size = size / factor if copied else size
        self.workbench._ui_font_base_sizes[name] = base_size
        with self.suspend():
            self.workbench._apply_ui_font_zoom(font, base_size, factor)

    def configured(self, font, options):
        name = str(font)
        if name not in self.origins:
            return options
        size = int(options["size"])
        factor = self._current_factor()
        copied = self.origins[name]
        self.workbench._ui_font_base_sizes[name] = size / factor if copied else size
        if not copied and size:
            scaled = max(1, round(abs(size) * factor))
            return {**options, "size": -scaled if size < 0 else scaled}
        return options

    def _current_factor(self):
        if not getattr(self.workbench, "_font_zoom_ready", True):
            return 1.0
        return self.workbench.get_option("view.zoom_factor")

    def inline_font(self, specification):
        if not isinstance(specification, str):
            return specification
        try:
            if specification in self.workbench.tk.splitlist(
                self.workbench.tk.call("font", "names")
            ):
                return specification
            parts = self.workbench.tk.splitlist(specification)
            if len(parts) < 2:
                return specification
            size = int(parts[1])
        except (ValueError, tk.TclError):
            return specification

        if parts not in self.inline_fonts:
            try:
                font = tk_font.Font(root=self.workbench, font=specification)
                font.configure(size=size)
            except tk.TclError:
                return specification
            self.inline_fonts[parts] = font
        return self.inline_fonts[parts]
