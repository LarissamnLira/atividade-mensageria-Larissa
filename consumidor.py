"""
Consumidor: retira mensagens da fila, valida a compatibilidade ABO/Rh (gera a
guia) e so entao APAGA a mensagem. Se o processamento falhar, a mensagem NAO e
apagada e volta para a fila apos o visibility timeout (ApproximateReceiveCount
aumenta); apos 3 tentativas ela cai na DLQ.

Rode um (ou dois, em terminais separados):
    python consumidor.py
"""
import json
import os
import boto3
import compatibilidade

sqs = boto3.client(
    "sqs", endpoint_url="http://localhost:9324", region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x")
url = sqs.get_queue_url(QueueName="guias")["QueueUrl"]


def processar(pedido):
    if "requisicaoId" not in pedido:
        raise ValueError("mensagem sem requisicaoId")
    ok = compatibilidade.compativel(pedido["doador"], pedido["receptor"])
    guia = "G-" + pedido["requisicaoId"]
    status = "COMPATIVEL" if ok else "INCOMPATIVEL"
    print(os.getpid(), "guia", guia, pedido["doador"], "->", pedido["receptor"], status)


while True:
    resp = sqs.receive_message(
        QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=10,
        MessageSystemAttributeNames=["ApproximateReceiveCount"])
    for m in resp.get("Messages", []):
        try:
            processar(json.loads(m["Body"]))
            sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])
        except Exception as e:
            print(os.getpid(), "falhou; volta para a fila:", e, m.get("Attributes"))
