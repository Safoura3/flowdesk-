"""Point d'entree : lance le serveur web FlowDesk."""
from flowdesk import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
