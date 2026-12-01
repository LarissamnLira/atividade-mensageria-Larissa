"""
Le as mensagens que foram parar na DLQ (guias-dlq) e mostra quantas sao e o
corpo de cada uma. Serve de evidencia de que a mensagem invalida saiu da fila
principal apos 3 tentativas (maxReceiveCount=3).

    python ver_dlq.py
"""
import boto3

sqs = boto3.client(
    "sqs", endpoint_url="http://localhost:9324", region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x")
url = sqs.get_queue_url(QueueName="guias-dlq")["QueueUrl"]

resp = sqs.receive_message(
    QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=2,
    VisibilityTimeout=0)
msgs = resp.get("Messages", [])
print(f"Mensagens na DLQ (guias-dlq): {len(msgs)}")
for m in msgs:
    print(" ->", m["Body"])