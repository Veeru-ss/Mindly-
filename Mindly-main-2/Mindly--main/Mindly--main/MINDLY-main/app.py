from pathlib import Path
import sys

PROJECT_DIR = Path(__file__).resolve().parent / "MINDLY"
sys.path.insert(0, str(PROJECT_DIR))

from app import app  # noqa: E402


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5002)
