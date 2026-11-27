# TrustLine – Digital Banking & Transaction Analytics Platform

TrustLine is an academic web-based banking simulation built using HTML, CSS, JavaScript, Node.js, Express and MySQL.

It includes account authentication, bank management, payment workflows, transaction history and Python-based transaction analytics.

## Features

- User registration and login
- Google OAuth authentication
- MySQL-backed user and bank data
- Bank account management
- Payment and QR payment interfaces
- Transaction passbook and history
- Notifications and rewards
- Exploratory Data Analysis (EDA)
- Transaction visualization
- Isolation Forest-based anomaly detection

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Node.js, Express.js |
| Database | MySQL |
| Authentication | Passport.js, Google OAuth |
| Analytics | Python, Pandas, NumPy |
| Machine Learning | Scikit-learn, Isolation Forest |
| Visualization | Matplotlib, Plotly, Streamlit |

## Prerequisites

- Node.js and npm
- MySQL Server
- Python 3 and pip

## Installation

1. Install Node.js, npm and MySQL.
2. Create the database: CREATE DATABASE trustline_db;
3. Copy environment template: cp .env.example .env
4. Configure your MySQL and OAuth credentials in .env.
5. Install dependencies: npm install
6. Start backend: npm start
7. Open http://localhost:3001 in your browser.

## Python Analytics

From the project root, run:

- python3 -m venv analytics/venv
- source analytics/venv/bin/activate
- pip install -r analytics/requirements.txt
- cd analytics
- python transaction_analysis.py
- streamlit run dashboard.py

## Security Disclaimer

TrustLine is an academic banking simulation, not a production banking application. Do not enter real banking credentials or upload real financial data. Keep .env and API keys private.
