import json
import os
import tempfile
import pytest
import sys

# Apuntar al directorio raiz del proyecto
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Parchamos TASKS_FILE antes de importar server
import server as srv


@pytest.fixture(autouse=True)
def tmp_tasks_file(tmp_path, monkeypatch):
    """Cada test usa un archivo temporal limpio."""
    tmp_file = tmp_path / "tasks.json"
    monkeypatch.setattr(srv, "TASKS_FILE", str(tmp_file))
    yield str(tmp_file)


# --- Test 1 ---
def test_load_tasks_archivo_inexistente():
    """load_tasks retorna lista vacia si el archivo no existe."""
    result = srv.load_tasks()
    assert result == []


# --- Test 2 ---
def test_save_and_load_tasks():
    """save_tasks persiste tareas y load_tasks las recupera correctamente."""
    tareas = [{"id": 1, "nombre": "Tarea A", "descripcion": "Desc", "prioridad": "alta", "completada": False}]
    srv.save_tasks(tareas)
    result = srv.load_tasks()
    assert len(result) == 1
    assert result[0]["nombre"] == "Tarea A"


# --- Test 3 ---
def test_add_task_exitoso():
    """add_task agrega una tarea correctamente y retorna mensaje de confirmacion."""
    msg = srv.add_task("Nueva tarea", "Descripcion de prueba", "media")
    assert "ID 1" in msg
    assert "media" in msg
    tareas = srv.load_tasks()
    assert len(tareas) == 1
    assert tareas[0]["completada"] == False


# --- Test 4 ---
def test_add_task_prioridad_invalida():
    """add_task retorna error si la prioridad no es alta/media/baja."""
    msg = srv.add_task("Tarea", "Desc", "urgente")
    assert "Error" in msg
    assert srv.load_tasks() == []


# --- Test 5 ---
def test_complete_task_exitoso():
    """complete_task marca correctamente una tarea existente como completada."""
    srv.add_task("Tarea para completar", "Desc", "baja")
    msg = srv.complete_task(1)
    assert "completada" in msg
    tareas = srv.load_tasks()
    assert tareas[0]["completada"] == True


# --- Test 6 ---
def test_complete_task_no_existe():
    """complete_task retorna error si el ID no existe."""
    msg = srv.complete_task(99)
    assert "Error" in msg


# --- Test 7 ---
def test_complete_task_ya_completada():
    """complete_task avisa si la tarea ya estaba completada."""
    srv.add_task("Tarea", "Desc", "alta")
    srv.complete_task(1)
    msg = srv.complete_task(1)
    assert "ya estaba completada" in msg