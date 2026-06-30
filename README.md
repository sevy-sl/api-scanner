# API Scanner

A FastAPI application that analyzes websites for basic security issues

## Default Page

![Default Page](assets/index-page.png)

## Features

- Security header analysis
- HTTPS checks
- Redirect analysis
- Server information exposure checks

## Installation

### 1. Clone repository

```
git clone https://github.com/sevy-sl/api-scanner.git
cd api-scanner
```

### 2. Create virtual environment

```
python3 -m venv venv  
source venv/bin/activate  # Windows: venv\Scripts\activate  
```

### 3. Install dependencies

```
pip install -r requirements.txt
```

### 4. Run

```
fastapi dev
```