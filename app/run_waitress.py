from waitress import serve
from app import app  # make sure your app folder has __init__.py with Flask instance
from app import create_app

if __name__ == "__main__":
    app = create_app()
    print("Starting Waitress server on http://0.0.0.0:5002")
    serve(app, host="0.0.0.0", port=5002, threads=8)
