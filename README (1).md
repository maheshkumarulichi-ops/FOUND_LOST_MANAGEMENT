# Smart Campus Lost & Found
PDAP project by U. Mahesh (261FA18714), CSE AIML, Vignan University.

## Folder layout
```
backend/                Flask API (Python)
  app.py                routes + app setup
  config.py             settings
  requirements.txt
  database/db.py        SQLite helpers
  database/schema.sql   tables
  matching/engine.py    attribute + keyword matching
  uploads/              uploaded item photos
frontend/               HTML / CSS / JavaScript
  index.html            login + register
  pages/                dashboard, report, search, my-reports, admin
  css/style.css         design system
  js/                   api.js, auth.js, dashboard.js, report.js, search.js, myreports.js, admin.js
```

## Run
```
cd backend
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

Make an admin: register normally, then run
`sqlite3 database/campus.db "UPDATE users SET role='admin' WHERE email='you@vignan.ac.in';"`

## Honest scope
- Implemented: login, lost/found reports, photo upload, search, possible-match suggestions (category, colour, brand, keywords, location), claim requests, status tracking, admin moderation.
- Matching is a suggestion, never proof of ownership. The finder approves a claim after verifying.
- Not implemented (future): AI image similarity, QR codes, mobile app, campus map, real-time notifications.
- Database is SQLite for easy demos; the SQL in schema.sql ports to MySQL with small changes.
