# run locally with: python app.py
import os

from campuspool import create_app

app = create_app()

if __name__ == "__main__":
    # 5000 is taken by airplay on mac
    port = int(os.environ.get("PORT", 5001))
    app.run(host="127.0.0.1", port=port, debug=True)
