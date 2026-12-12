import tkinter as tk
import tkinter.font as tk_font
import unittest

import thonny
from thonny.font_zoom import FontZoomTracker, install_font_tracking
from thonny.workbench import Workbench


class FontWorkbench:
    update_fonts = Workbench.update_fonts
    _apply_ui_font_zoom = Workbench._apply_ui_font_zoom
    _guard_font_size = Workbench._guard_font_size
    _compute_treeview_rowheight = Workbench._compute_treeview_rowheight

    def __init__(self):
        self.options = {
            "view.zoom_factor": 1.0,
            "view.editor_font_size": 20,
            "view.editor_font_family": "Courier",
            "view.io_font_size": 12,
            "view.io_font_family": "Courier",
        }
        self._ui_font_base_sizes = {}
        self._font_zoom_factor = 1.0
        self._editor_notebook = None

    def get_option(self, name):
        return self.options[name]

    def get_view(self, name, create=False):
        raise LookupError(name)


class SimpleModeWorkbench:
    _toggle_font_size = Workbench._toggle_font_size

    def __init__(self):
        self.factor = 1.0

    def get_option(self, name):
        return self.factor

    def winfo_screenwidth(self):
        return 1440

    def _set_zoom_factor(self, factor):
        self.factor = factor

    def wm_geometry(self):
        return "1000x800+10+10"

    def geometry(self, value):
        pass


class SimpleModeZoomTests(unittest.TestCase):
    def test_button_advances_on_each_press_with_rounded_presets(self):
        workbench = SimpleModeWorkbench()
        workbench._toggle_font_size()
        first = workbench.factor
        workbench._toggle_font_size()

        self.assertGreater(workbench.factor, first)


class ZoomFontTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.withdraw()
        self.fonts = [
            tk_font.Font(name=name, size=12)
            for name in (
                "IOFont",
                "BoldIOFont",
                "UnderlineIOFont",
                "ItalicIOFont",
                "BoldItalicIOFont",
                "EditorFont",
                "SmallEditorFont",
                "BoldEditorFont",
                "ItalicEditorFont",
                "BoldItalicEditorFont",
            )
        ]
        self.ui_font = tk_font.Font(name="TestUiFont", size=10)
        self.workbench = FontWorkbench()
        self.workbench.tk = self.root.tk
        self.workbench._font_zoom_tracker = FontZoomTracker(self.workbench)
        self.previous_workbench = thonny._workbench
        thonny._workbench = self.workbench
        install_font_tracking()
        self.workbench.update_fonts()

    def tearDown(self):
        thonny._workbench = self.previous_workbench
        self.root.destroy()

    def test_zoom_scales_editor_shell_and_ui_fonts_from_their_bases(self):
        self.workbench.options["view.zoom_factor"] = 1.5
        self.workbench.update_fonts()

        self.assertEqual(tk_font.nametofont("EditorFont").cget("size"), 30)
        self.assertEqual(tk_font.nametofont("IOFont").cget("size"), 18)
        self.assertEqual(self.ui_font.cget("size"), 15)

    def test_reset_restores_original_sizes_after_multiple_changes(self):
        self.workbench.options["view.zoom_factor"] = 1.5
        self.workbench.update_fonts()
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.workbench.options["view.zoom_factor"] = 1.0
        self.workbench.update_fonts()

        self.assertEqual(self.ui_font.cget("size"), 10)

    def test_font_copied_while_zoomed_is_not_scaled_twice(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        copied_font = self.ui_font.copy()
        self.workbench.update_fonts()

        self.assertEqual(copied_font.cget("size"), 20)

    def test_pixel_font_retains_its_unit_when_zoomed(self):
        pixel_font = tk_font.Font(name="PixelFont", size=-10)
        self.workbench.update_fonts()
        self.workbench.options["view.zoom_factor"] = 1.5
        self.workbench.update_fonts()

        self.assertEqual(pixel_font.cget("size"), -15)

    def test_plugin_font_created_after_zoom_is_scaled_immediately(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        plugin_font = tk_font.Font(name="PluginFont", size=10)

        self.assertEqual(plugin_font.cget("size"), 20)

    def test_plugin_font_returns_to_base_size_on_reset(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        plugin_font = tk_font.Font(name="PluginFont", size=10)
        self.workbench.options["view.zoom_factor"] = 1.0

        self.workbench.update_fonts()

        self.assertEqual(plugin_font.cget("size"), 10)

    def test_new_plugin_font_size_change_is_scaled_from_base(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        plugin_font = tk_font.Font(name="PluginFont", size=10)

        plugin_font.configure(size=12)

        self.assertEqual(plugin_font.cget("size"), 24)

    def test_copied_font_size_change_is_already_zoomed(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        copied_font = self.ui_font.copy()

        copied_font.configure(size=30)
        self.workbench.options["view.zoom_factor"] = 1.0
        self.workbench.update_fonts()

        self.assertEqual(copied_font.cget("size"), 15)

    def test_font_in_another_tk_interpreter_is_not_scaled(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        other_root = tk.Tk()
        try:
            other_font = tk_font.Font(root=other_root, size=10)
            self.assertEqual(other_font.cget("size"), 10)
        finally:
            other_root.destroy()

    def test_inline_widget_font_created_after_zoom_scales_and_resets(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        label = tk.Label(self.root, font=("Helvetica", 12))
        label_font = tk_font.nametofont(label.cget("font"))
        self.assertEqual(label_font.cget("size"), 24)

        self.workbench.options["view.zoom_factor"] = 1.0
        self.workbench.update_fonts()

        self.assertEqual(label_font.cget("size"), 12)

    def test_inline_font_created_during_startup_uses_saved_zoom(self):
        self.workbench._font_zoom_ready = False
        self.workbench.options["view.zoom_factor"] = 2.0
        label = tk.Label(self.root, font=("Helvetica", 12))
        label_font = tk_font.nametofont(label.cget("font"))
        self.assertEqual(label_font.cget("size"), 12)

        self.workbench.update_fonts()
        self.workbench._font_zoom_ready = True

        self.assertEqual(label_font.cget("size"), 24)

    def test_inline_text_tag_pixel_font_retains_its_unit(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        widget = tk.Text(self.root)
        widget.tag_configure("highlight", font=("Helvetica", -12, "bold"))
        tag_font = tk_font.nametofont(widget.tag_cget("highlight", "font"))

        self.assertEqual(tag_font.cget("size"), -24)

    def test_tcl_font_created_after_zoom_scales_and_resets(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.root.tk.call("font", "create", "TclPluginFont", "-size", 10)
        plugin_font = tk_font.nametofont("TclPluginFont")
        self.assertEqual(plugin_font.cget("size"), 20)

        self.workbench.options["view.zoom_factor"] = 1.0
        self.workbench.update_fonts()

        self.assertEqual(plugin_font.cget("size"), 10)

    def test_tcl_font_size_change_is_scaled_from_base(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.root.tk.call("font", "create", "TclPluginFont", "-size", 10)

        self.root.tk.call("font", "configure", "TclPluginFont", "-size", 12)

        self.assertEqual(tk_font.nametofont("TclPluginFont").cget("size"), 24)

    def test_tcl_inline_widget_font_scales_when_created_and_on_reset(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.root.tk.call("label", ".tcllabel", "-font", ("Helvetica", 12))
        name = self.root.tk.call(".tcllabel", "cget", "-font")
        label_font = tk_font.nametofont(name)
        self.assertEqual(label_font.cget("size"), 24)

        self.workbench.options["view.zoom_factor"] = 1.0
        self.workbench.update_fonts()

        self.assertEqual(label_font.cget("size"), 12)

    def test_tcl_widget_reconfiguration_scales_inline_font(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.root.tk.call("label", ".tcllabel")
        self.root.tk.call(".tcllabel", "configure", "-font", ("Helvetica", 14))
        name = self.root.tk.call(".tcllabel", "cget", "-font")

        self.assertEqual(tk_font.nametofont(name).cget("size"), 28)

    def test_tcl_widget_text_matching_font_option_is_unchanged(self):
        self.root.tk.call("label", ".tcllabel", "-text", "-font", "-foreground", "black")

        self.assertEqual(self.root.tk.call(".tcllabel", "cget", "-text"), "-font")

    def test_tcl_canvas_text_inline_font_is_scaled(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.root.tk.call("canvas", ".tclcanvas")
        item = self.root.tk.call(".tclcanvas", "create", "text", 0, 0, "-font", ("Helvetica", 12))
        name = self.root.tk.call(".tclcanvas", "itemcget", item, "-font")

        self.assertEqual(tk_font.nametofont(name).cget("size"), 24)

    def test_tcl_text_tag_inline_font_is_scaled(self):
        self.workbench.options["view.zoom_factor"] = 2.0
        self.workbench.update_fonts()
        self.root.tk.call("text", ".tcltext")
        self.root.tk.call(".tcltext", "tag", "configure", "tag", "-font", ("Helvetica", 12))
        name = self.root.tk.call(".tcltext", "tag", "cget", "tag", "-font")

        self.assertEqual(tk_font.nametofont(name).cget("size"), 24)


if __name__ == "__main__":
    unittest.main()
