release: python manage.py migrate --noinput && python manage.py clear_unpaid_orders
web: python manage.py collectstatic --noinput && gunicorn goldenpasturesbeef.wsgi --log-file - --bind 0.0.0.0:$PORT