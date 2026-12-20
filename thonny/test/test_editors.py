from unittest import mock

from thonny import editors
from thonny.editors import Editor, EditorNotebook


def _create_editor(modified, save_result=None):
    editor = mock.Mock(spec=Editor)
    editor.is_modified.return_value = modified
    editor.save_file.return_value = save_result
    return editor


def _create_notebook(all_editors):
    notebook = mock.Mock(spec=EditorNotebook)
    notebook.get_all_editors.return_value = all_editors
    return notebook


def test_check_allow_closing_saves_all_modified_editors(monkeypatch):
    monkeypatch.setattr(editors.messagebox, "askyesnocancel", mock.Mock(return_value=True))
    first = _create_editor(True, "file:///first.py")
    unmodified = _create_editor(False)
    second = _create_editor(True, "file:///second.py")
    notebook = _create_notebook([first, unmodified, second])

    assert EditorNotebook.check_allow_closing(notebook) is True
    first.save_file.assert_called_once_with()
    second.save_file.assert_called_once_with()
    unmodified.save_file.assert_not_called()


def test_check_allow_closing_editor_after_saving(monkeypatch):
    monkeypatch.setattr(editors.messagebox, "askyesnocancel", mock.Mock(return_value=True))
    editor = _create_editor(True, "file:///first.py")
    notebook = _create_notebook([editor])

    assert EditorNotebook.check_allow_closing(notebook, editor) is True
    editor.save_file.assert_called_once_with()


def test_check_allow_closing_when_saving_fails(monkeypatch):
    monkeypatch.setattr(editors.messagebox, "askyesnocancel", mock.Mock(return_value=True))
    first = _create_editor(True, None)
    second = _create_editor(True, "file:///second.py")
    notebook = _create_notebook([first, second])

    assert EditorNotebook.check_allow_closing(notebook) is False
    first.save_file.assert_called_once_with()
    second.save_file.assert_not_called()
