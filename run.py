from app import create_app
from app.database import init_db
from app.migrations import migrate

init_db()
migrate()

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
