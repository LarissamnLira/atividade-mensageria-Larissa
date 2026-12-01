"""
Cria a fila principal 'guias' e a fila de mensagens mortas 'guias-dlq' no ElasticMQ.
A fila principal tem VisibilityTimeout=15 e uma RedrivePolicy: depois de 3
tentativas falhas (maxReceiveCount=3), a mensagem vai para a DLQ.

Rode uma vez, com o ElasticMQ no ar:
    python criar_filas.py
"""
import json
import boto3

sqs = boto3.client(
    "sqs", endpoint_url="http://localhost:9324", region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x")

# 1) Fila de mensagens mortas (DLQ)
dlq_url = sqs.create_queue(QueueName="guias-dlq")["QueueUrl"]
dlq_arn = sqs.get_queue_attributes(
    QueueUrl=dlq_url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]

# 2) Fila principal com visibility timeout e DLQ (3 tentativas -> DLQ)
redrive = json.dumps({"deadLetterTargetArn": dlq_arn, "maxReceiveCount": "3"})
fila_url = sqs.create_queue(QueueName="guias", Attributes={
    "VisibilityTimeout": "15",
    "RedrivePolicy": redrive,
})["QueueUrl"]

print("DLQ criada :", dlq_url)
print("Fila criada:", fila_url)
print("Pronto. maxReceiveCount=3, VisibilityTimeout=15s.")
