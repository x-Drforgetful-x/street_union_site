# Street Union System

Django website + private backoffice for quotes, invoices, clients, products, categories and line items.

## Local test

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/backoffice/
```

## GitHub upload

```bash
git init
git add .
git commit -m "Deploy ready Street Union system"
git branch -M main
git remote add origin https://github.com/x-Drforgetful-x/street-union-system.git
git push -u origin main
```

If remote already exists:

```bash
git remote set-url origin https://github.com/x-Drforgetful-x/street-union-system.git
git push -u origin main
```

## Render settings

Create a new **Web Service** and make sure the runtime is **Python 3**.

Build Command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput
```

Start Command:

```bash
gunicorn config.wsgi:application
```

Environment Variables:

```text
PYTHON_VERSION=3.12.8
DEBUG=False
SECRET_KEY=make-a-long-random-secret-key
ALLOWED_HOSTS=.onrender.com
CSRF_TRUSTED_ORIGINS=https://*.onrender.com
```

After deploy, open Render Shell:

```bash
python manage.py createsuperuser
python manage.py seed_products
```

## Secure staff login and roles

The public website is open at `/`.
The private system is locked behind `/backoffice/` and now requires an active Django staff account.

Role groups created by `python manage.py setup_staff_roles`:

- Owner Admin
- Manager
- Sales Quotes
- Designer
- View Only

### Render environment variables for first login

Add these in Render → Environment:

```text
DJANGO_ADMIN_USERNAME=StreetUnion
DJANGO_ADMIN_PASSWORD=your-private-password-here
DJANGO_ADMIN_EMAIL=admin@streetunion.co.za
```

Do not place the real password inside GitHub files.

### Render build command

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput && python manage.py seed_products && python manage.py setup_staff_roles
```

### Render start command

```bash
gunicorn config.wsgi:application
```
