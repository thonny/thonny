# -*- coding: utf-8 -*-

import tkinter as tk
import tkinter.font as tk_font

from thonny import get_workbench, ui_utils
from thonny.common import ValueInfo
from thonny.languages import tr
from thonny.ui_utils import TreeFrame

MAX_REPR_LENGTH_IN_GRID = 100


def format_object_id(object_id):
    # this format aligns with how Python shows memory addresses
    if object_id is None:
        return None
    else:
        return "0x" + hex(object_id)[2:]  # .rjust(8,'0')


def parse_object_id(object_id_repr):
    return int(object_id_repr, base=16)


class MemoryFrame(TreeFrame):
    def __init__(self, master, columns, show_statusbar=False, consider_heading_stripe=True):
        TreeFrame.__init__(
            self,
            master,
            columns,
            show_statusbar=show_statusbar,
            consider_heading_stripe=consider_heading_stripe,
        )

        font = tk_font.nametofont("TkDefaultFont").copy()
        font.configure(underline=True)
        self.tree.tag_configure("hovered", font=font)

    def stop_debugging(self):
        self._clear_tree()

    def show_selected_object_info(self):
        object_id = self.get_object_id()
        if object_id is not None:
            get_workbench().event_generate("ObjectSelect", object_id=object_id)

    def get_object_id(self):
        iid = self.tree.focus()
        if iid != "":
            # NB! Assuming id is second column!
            id_str = self.tree.item(iid)["values"][1]
            if id_str in ["", None, "None"]:
                return None

            return parse_object_id(id_str)

        return None


class VariablesFrame(MemoryFrame):
    def __init__(self, master, consider_heading_stripe=True, show_types=False):
        self._show_types = show_types
        self._sort_column = "name"
        self._sort_reverse = False
        self._variables = None
        MemoryFrame.__init__(
            self,
            master,
            ("name", "id", "type", "value"),
            consider_heading_stripe=consider_heading_stripe,
        )

        self.tree.column("name", width=120, anchor=tk.W, stretch=False)
        self.tree.column("id", width=450, anchor=tk.W, stretch=True)
        self.tree.column("type", width=90, anchor=tk.W, stretch=False)
        self.tree.column("value", width=450, anchor=tk.W, stretch=True)

        self.tree.heading("name", text=tr("Name"), anchor=tk.W)
        self.tree.heading("id", text=tr("Value ID"), anchor=tk.W)
        self.tree.heading("type", text=tr("Type"), anchor=tk.W)
        self.tree.heading("value", text=tr("Value"), anchor=tk.W)
        if self._show_types:
            self._update_sort_headings()

        get_workbench().bind("ShowView", self._update_memory_model, True)
        get_workbench().bind("HideView", self._update_memory_model, True)
        self._update_memory_model()
        self.tree.tag_configure(
            "group_title",
            font="BoldTkDefaultFont",
            background=ui_utils.lookup_style_option(".", "background"),
        )

    def destroy(self):
        MemoryFrame.destroy(self)
        get_workbench().unbind("ShowView", self._update_memory_model)
        get_workbench().unbind("HideView", self._update_memory_model)

    def _update_memory_model(self, event=None):
        if get_workbench().in_heap_mode():
            self.tree.configure(displaycolumns=("name", "id"))
            # self.tree.columnconfigure(1, weight=1, width=400)
            # self.tree.columnconfigure(2, weight=0)
        else:
            self.tree.configure(
                displaycolumns=("name", "type", "value") if self._show_types else ("name", "value")
            )
            # self.tree.columnconfigure(1, weight=0)
            # self.tree.columnconfigure(2, weight=1, width=400)

    def _update_sort_headings(self):
        for column, label in (
            ("name", tr("Name")),
            ("id", tr("Value ID")),
            ("type", tr("Type")),
            ("value", tr("Value")),
        ):
            indicator = (
                (" ▼" if self._sort_reverse else " ▲") if column == self._sort_column else ""
            )
            self.tree.heading(
                column, text=label + indicator, command=lambda col=column: self._sort_by(col)
            )

    def _sort_by(self, column):
        self._sort_reverse = not self._sort_reverse if self._sort_column == column else False
        self._sort_column = column
        self._update_sort_headings()
        self.update_variables(self._variables)

    def _sort_key(self, name, value):
        if self._sort_column == "name":
            return (name.startswith("_"), name)
        if self._sort_column == "id":
            return format_object_id(value.id) or "" if isinstance(value, ValueInfo) else ""
        if self._sort_column == "type":
            return (value.type_str or "") if isinstance(value, ValueInfo) else ""
        return str(value.repr if isinstance(value, ValueInfo) else value or "")

    def update_variables(self, all_variables):
        self._variables = all_variables
        self._clear_tree()

        if not all_variables:
            return

        if isinstance(all_variables, list):
            groups = all_variables
        else:
            groups = [("", all_variables)]

        for group_title, variables in groups:
            if group_title:
                node_id = self.tree.insert("", "end", tags=("group_title",))
                self.tree.set(node_id, "name", group_title)

            for name in sorted(
                variables,
                key=lambda name: self._sort_key(name, variables[name]),
                reverse=self._sort_reverse,
            ):
                node_id = self.tree.insert("", "end", tags="item")
                self.tree.set(node_id, "name", name)
                if isinstance(variables[name], ValueInfo):
                    description = variables[name].repr
                    id_str = variables[name].id
                else:
                    description = variables[name]
                    id_str = None

                self.tree.set(node_id, "id", format_object_id(id_str))
                self.tree.set(
                    node_id,
                    "type",
                    (
                        variables[name].type_str or ""
                        if isinstance(variables[name], ValueInfo)
                        else ""
                    ),
                )
                self.tree.set(node_id, "value", description)

    def on_select(self, event):
        self.show_selected_object_info()
