FROM --platform=linux/amd64 python:3.9-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get -y update
RUN apt-get -y install gettext

WORKDIR /app
COPY . /app/

COPY webapp/settings.example.py webapp/settings.py

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

RUN python manage.py collectstatic --noinput
RUN python manage.py compilemessages

# Migrations are ran by Kubernetes init container!!
# RUN python manage.py migrate

EXPOSE 8000

CMD ["gunicorn", "--limit-request-line=0", "--limit-request-fields=32768", "--limit-request-field_size=0", "--log-level=debug" ,"--workers=3", "--timeout=600", "--graceful-timeout=60", "--keep-alive=60", "--bind=0.0.0.0:8000", "directory.wsgi"]
