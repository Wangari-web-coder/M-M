# M &M Spa, Salon & Barbershop

Full-stack salon website using Django, Python, HTML templates, CSS, JavaScript, and React.

## Setup

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Node and React

The page currently uses React from a CDN and Django serves the frontend files. A `package.json` is included for a Node/Vite workflow, but Node is not installed on this machine yet.

After installing Node.js:

```powershell
npm install
npm run dev
```
