# CampusPool
Carpooling for Cardiff Met students, by Bilaal and Inayat.

What works so far:
- sign up with a Cardiff Met email (consent box) and log in
- post a lift, see lifts on the home page
- join and leave a lift, seats left updates
- chat on a lift (only the driver and passengers can see it)
- friendly 404 / 500 pages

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
On Windows use `py` instead of `python3`, and activate with `.\.venv\Scripts\Activate.ps1`.
If PowerShell says running scripts is disabled, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` first (only affects that window).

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
