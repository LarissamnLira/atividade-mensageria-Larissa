"""
Produtor: publica 20 pedidos validos (com requisicaoId, doador e receptor) e
1 mensagem invalida (sem requisicaoId). A invalida vai falhar no consumidor,
voltar apos o visibility timeout e, apos 3 tentativas, ir para a DLQ.

    python produtor.py
"""
import json
import boto3

sqs = boto3.client(
    "sqs", endpoint_url="http://localhost:9324", region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x")
url = sqs.get_queue_url(QueueName="guias")["QueueUrl"]

tipos = ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"]
for i in range(1, 21):
    pedido = {
        "requisicaoId": f"R-{i:03d}",
        "hospital": "H-Recife",
        "doador": tipos[i % 8],
        "receptor": tipos[(i * 3) % 8],
    }
    sqs.send_message(QueueUrl=url, MessageBody=json.dumps(pedido))

# mensagem invalida: sem requisicaoId -> o consumidor vai recusar
sqs.send_message(QueueUrl=url, MessageBody=json.dumps({"hospital": "H-Recife"}))

print("21 mensagens enviadas (20 validas + 1 invalida)")
