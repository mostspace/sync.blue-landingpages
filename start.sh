source venv/bin/activate

echo Killing earlier gunicorn3 processes...
pkill -f gunicorn

django-admin compilemessages
python3 manage.py collectstatic --noinput

# Start gunicorn web server
gunicorn --limit-request-line=0 --limit-request-fields=32768 --limit-request-field_size=0 --log-level=debug --workers=3 --timeout=600 --graceful-timeout=60 --keep-alive=60 --bind 127.0.0.1:8000 webapp.wsgi
