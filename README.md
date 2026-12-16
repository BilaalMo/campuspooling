# CampusPool
A carpooling web based app created by Bilaal and Inayat for Cardiff Met students (SEN5002).
Still a work in progress.

## Running it
Needs Python 3.12+.

```
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then go to http://127.0.0.1:5001/health. It's on 5001 because macs use 5000 for airplay.
On windows use `python` instead of `python3` and `.venv\Scripts\activate`.

## Tests
```
pip install -r requirements-dev.txt
pytest
flake8
```

## Docker
```
cd server
docker build -t campuspool .
docker run -p 5001:5000 campuspool
```
