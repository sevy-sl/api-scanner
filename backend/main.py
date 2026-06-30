from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from .scanner import scan_url


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)


@app.get('/', response_class=HTMLResponse)
async def root():
    res = ''
    with open('frontend/index.html', 'r') as template:
        for line in template:
            res += line
    return res


@app.get('/scan')
async def scan(url: str):
    res = await scan_url(url)
    return res