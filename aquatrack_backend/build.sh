#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput

if [ "${AUTO_SEED_DEMO:-false}" = "true" ]; then
  python manage.py seed_demo_data
fi
