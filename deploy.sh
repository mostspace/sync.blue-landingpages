#!/bin/bash
git pull

python3.9 manage.py migrate
python3.9 manage.py collectstatic --noinput
python3.9 manage.py compilemessages

GUNICORN_PID=$(ps fax | grep 'gunicorn3' | grep -v 'grep' | awk 'NR==1{print $1}')
kill -HUP $GUNICORN_PID