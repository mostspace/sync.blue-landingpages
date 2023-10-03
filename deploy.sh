#!/bin/bash
git pull

source venv/bin/activate

python3.11 manage.py migrate
python3.11 manage.py collectstatic --noinput
python3.11 manage.py compilemessages

GUNICORN_PID=$(ps fax | grep 'gunicorn' | grep -v 'grep' | awk 'NR==1{print $1}')
kill -HUP $GUNICORN_PID