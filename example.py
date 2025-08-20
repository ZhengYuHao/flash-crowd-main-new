import json
import httpx
from httpx import Timeout
import asyncio

authorization = 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3Nzg1MTMxNTgsInN1YiI6IjQzIn0.Aa_Nxt0YQ7SvlRCCAH6I-EkQ219dUqfM_aTXlh4KxW4'
server_url = 'https://sapperapi.jxselab.com/api/v1/sapper/agent/generate_answer/c50f31b5-9729-4edc-b582-6e9cfbb5d67e'

async def main():
    query = '生成高锰酸钾制氧气'
    headers = {
        "Content-Type": 'application/json',
        "Authorization": authorization
    }
    data = {
        "message": query
    }
    async with httpx.AsyncClient(timeout=Timeout(60.0, read=360.0)) as client:
        async with client.stream("POST", server_url, headers=headers, json=data) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    payload = json.loads(line[6:])
                    result = payload
                    for key in ['current_unit', 'output', 'content']:
                        result = result.get(key, "")
                        if not result: break
                    if result: print(result, end="", flush=True)
                    if payload.get("choices") and payload["choices"][0].get("finish_reason") == "stop":
                        break

asyncio.run(main())