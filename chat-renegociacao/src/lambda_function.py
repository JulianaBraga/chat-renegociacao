import os
import json
import uuid
import asyncio
import requests
from src.agent import build_agent
from typing import Any, Dict, Optional

agent = build_agent()

async def invoke_agent(dict_message: Dict) -> dict:
    print('Instanciando agente...')
    print(f"Session id usado: {dict_message.get('message_from')}")
    result = await agent.ainvoke(
        {"input": dict_message['message_content']},  # mensagem enviada pelo cliente
        config={"configurable": {"session_id": dict_message['message_from']}},  # histórico por sessão (estável por usuário)
    )

    print(f'Agent result >> {result}')
    return result

def send_message(input_content: Dict, agent_message: Dict) -> dict:
    BLIP_API_URL = 'https://msging.net/messages'
    TOKEN = os.getenv("AUTH_BLIP", "")
    if TOKEN:
        payload = {
            "id": str(uuid.uuid4()),
            "to": input_content['message_from'],
            "type": "text/plain",
            "content": agent_message['output']
        }
        print(f'Blip payload: {payload}')

        headers = {
            "Authorization": TOKEN,
            "Content-Type": "application/json"
        }

        response = requests.post(BLIP_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        try:
            return response.json()
        except ValueError:
            return {
                "status_code": response.status_code,
                "ok": response.ok,
                "content_type": response.headers.get("Content-Type", ""),
                "text": response.text
            }
    else:
        raise RuntimeError(
            "AUTH_BLIP não definido. Configure no ambiente!"
        )

def lambda_handler(event, context):
    print('Hello, Blip')
    webhook_response = json.loads(event['body'])
    if not (
        "type" in webhook_response and
        webhook_response['type'] == 'text/plain' and
        "from" in webhook_response and
        webhook_response["from"].endswith("gw.msging.net") and
        "to" in webhook_response and
        webhook_response["to"].endswith("msging.net")
    ):
        return {
            'statusCode': 200,
            'body': json.dumps({"message": "Mensagem não é de um usuário do Blip"})
        }
    
    print(f'BODY >> {webhook_response}')
    lambda_response = {
        'statusCode': 200,
        'body': {
            'message_id': webhook_response['id'],
            'message_content': webhook_response['content'],
            'message_from': webhook_response['from'],
            'message_to': webhook_response['to'],
            'message_metadata': webhook_response.get('metadata', {})
        }
    }
    print(lambda_response)
    result_agent = asyncio.run(invoke_agent(lambda_response['body']))
    print(f"Resultado final: {result_agent}")
    send_blip_message = send_message(lambda_response['body'], result_agent)
    print(f'Bye, Blip! Mensagem enviada: {send_blip_message}')
    return {
        'statusCode': lambda_response['statusCode'],
        'body': json.dumps(lambda_response['body'])
    }