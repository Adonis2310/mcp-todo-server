import sys
import os

_lib_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib")
if os.path.exists(_lib_path):
    sys.path.insert(0, _lib_path)

import json
from mcp.server.fastmcp import FastMCP

# Ruta al archivo donde se guardan las tareas
TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")

# Creamos la instancia del servidor MCP
mcp = FastMCP("todo-server")


def load_tasks():
    """Carga las tareas desde el archivo JSON. Si no existe, retorna lista vacia."""
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()
        return json.loads(content) if content else []


def save_tasks(tasks):
    """Guarda la lista de tareas en el archivo JSON."""
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)

@mcp.resource("tasks://all")
def get_all_tasks() -> str:
    """Retorna la lista completa de tareas en formato JSON."""
    tasks = load_tasks()
    return json.dumps(tasks, indent=2, ensure_ascii=False)

@mcp.tool()
def add_task(nombre: str, descripcion: str, prioridad: str) -> str:
    """
    Agrega una nueva tarea a la lista de pendientes.

    Args:
        nombre: Nombre corto de la tarea.
        descripcion: Descripcion detallada de la tarea.
        prioridad: Prioridad de la tarea, debe ser 'alta', 'media' o 'baja'.
    """
    prioridad = prioridad.lower()
    if prioridad not in ("alta", "media", "baja"):
        return "Error: la prioridad debe ser 'alta', 'media' o 'baja'."

    tasks = load_tasks()
    nuevo_id = (max([t["id"] for t in tasks], default=0)) + 1

    nueva_tarea = {
        "id": nuevo_id,
        "nombre": nombre,
        "descripcion": descripcion,
        "prioridad": prioridad,
        "completada": False
    }

    tasks.append(nueva_tarea)
    save_tasks(tasks)

    return f"Tarea '{nombre}' agregada con ID {nuevo_id} y prioridad {prioridad}."

@mcp.tool()
def complete_task(task_id: int) -> str:
    """
    Marca una tarea como completada dado su ID.

    Args:
        task_id: El ID numerico de la tarea a completar.
    """
    tasks = load_tasks()

    for tarea in tasks:
        if tarea["id"] == task_id:
            if tarea["completada"]:
                return f"La tarea {task_id} ('{tarea['nombre']}') ya estaba completada."
            tarea["completada"] = True
            save_tasks(tasks)
            return f"Tarea {task_id} ('{tarea['nombre']}') marcada como completada."

    return f"Error: no se encontro ninguna tarea con ID {task_id}."

@mcp.prompt()
def daily_summary() -> str:
    """Genera un resumen del estado actual de las tareas."""
    tasks = load_tasks()

    if not tasks:
        return "No hay tareas registradas todavia. Informa al usuario que la lista esta vacia."

    pendientes = [t for t in tasks if not t["completada"]]
    completadas = [t for t in tasks if t["completada"]]

    detalle_pendientes = "\n".join(
        f"- [{t['prioridad'].upper()}] {t['nombre']}: {t['descripcion']}"
        for t in pendientes
    )

    return f"""Genera un resumen diario del estado de las tareas con los siguientes datos:

Total de tareas: {len(tasks)}
Completadas: {len(completadas)}
Pendientes: {len(pendientes)}

Detalle de tareas pendientes:
{detalle_pendientes if detalle_pendientes else "Ninguna pendiente."}

Organiza el resumen destacando primero las tareas de prioridad alta, en un tono breve y profesional."""

if __name__ == "__main__":
    mcp.run()