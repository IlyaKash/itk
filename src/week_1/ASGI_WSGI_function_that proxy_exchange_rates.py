import json
import httpx
import asyncio
from io import BytesIO
import uvicorn

url_api="https://api.exchangerate-api.com/v4/latest"

async def app(scope, receive, send):
    assert scope["type"]=="http"
    

    #получаю /USD
    path=scope['path'].strip("/")
    if not path:
        await send_error(send, 400, "Currency code is required")
    
    currency=path.upper()

    try:
        rates_data=await fetch_exchange_rates(currency)
        await send_response(send, 200, rates_data)
        
    except httpx.HTTPStatusError as e:
        if e.response.status_code==404:
            await send_error(send, 404, f"Currency {currency} not found")
        else:
            await send_error(send, 500, f"Eternal server error: {str(e)}")


async def fetch_exchange_rates(currency):
    url=f"https://api.exchangerate-api.com/v4/latest/{currency}"

    #делаю запрос
    async with httpx.AsyncClient() as client:
        response=await client.get(url, timeout=30.0)
        response.raise_for_status()
        return response.json()
    
async def send_response(send, status_code, data):
    body=json.dumps(data).encode("utf-8")

    await send(
        {
            'type': 'http.response.start',
            'status': status_code,
            'headers': [
                [b'content-type', b'aplication/json'],
                [b'content-length', str(len(body)).encode()],
                [b'access-control-allow-origin', b'*'],
            ]
        }
    )

    await send(
        {
            'type': 'http.response.body',
            'body': body,
        }
    )

async def send_error(send, status_code, message):
    error_data={
        'error': True,
        'message': message,
        'status': status_code,
    }

    body=json.dumps(error_data).encode('utf-8')

    await send(
        {
            'type': 'http.response.start',
            'status': status_code,
            'headers': [
                [b'content-type', b'application/json'],
                [b'content-length', str(len(body)).encode()],
            ]
        }
    )

    await send({
        'type': 'http.response.body',
        'body': body,
    })

def wsgi_app(environ, start_response):
    #преобразование wsgi environ в asgi scope
    scope={
        'type': 'http',
        'method': environ['REQUEST_METHOD'],
        'path': environ['PATH_INFO'],
        'query_string': environ['QUERY_STRING'].encode(),
        'headers':[],
    }

    response={'status': 200, 'headers': [], 'body': b''}

    async def receive():
        return {'type': 'http.request', 'body': b''}
    
    async def send(message):
        if message['type']=='http.response.start':
            response['status']=message['status']
            response['headers']=message['headers']
        elif message['type']=='http.response.body':
            response['body']=message.get('body', b'')
    
    asyncio.run(app(scope, receive, send))

    status=f"{response['status']} OK"
    headers=[(name.decode(), value.decode()) for name, value in response['headers']]

    start_response(status, headers)
    return [response['body']]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
    #curl http://localhost:8000/USD