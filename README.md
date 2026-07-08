# API Scanner

A FastAPI application that analyzes websites for common security issues and stores scan history for authenticated users.

## Default Page

![Default Page](assets/index-page.png)

## Features

- Security header analysis
- HTTPS and redirect checks
- Server information exposure detection
- Security severity scoring by category
- User registration and authentication
- JWT-based authorization
- Scans history with SQLite
- API documentation with Swagger UI

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT authentication
- HTTPX

## How It Works

1. User creates an account
2. User logs in and receives a JWT token
3. Authenticated users can scan websites
4. Scan results are stored in the database
5. Users can view their previous scans

## Installation

### 1. Clone repository

```bash
git clone https://github.com/sevy-sl/api-scanner.git
cd api-scanner
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///./backend/app.db
```

### 5. Run

```bash
fastapi dev
```

## API Documentation

FastAPI automatically provides interactive API documentation:

```
http://127.0.0.1:8000/docs
```

You can register users, log in, authorize requests and test protected endpoints directly from Swagger UI.