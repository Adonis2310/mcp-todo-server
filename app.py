from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def index():
    return jsonify({
        "proyecto": "MCP Todo Server",
        "descripcion": "Servidor MCP para gestion de tareas pendientes",
        "autor": "Adonis Fabricio Fajardo Rojas",
        "tools": ["add_task", "complete_task"],
        "resources": ["tasks://all"],
        "prompts": ["daily_summary"],
        "repositorio": "https://github.com/Adonis2310/mcp-todo-server"
    })

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run()