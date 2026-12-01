# Evidências - Mensageria (ElasticMQ local)

Fila compatível com Amazon SQS, com produtor e consumidores, rodando localmente com o ElasticMQ. O consumidor valida a compatibilidade ABO/Rh e só confirma a mensagem após processar.

## E1. ElasticMQ no ar
A fila subiu com o visibility timeout de 15s e a DLQ (maxReceiveCount 3) configurados.

![ElasticMQ no ar](img/01-elasticmq-no-ar.png)

## E2. Filas criadas
Criação da fila `guias` e da fila de mensagens mortas `guias-dlq`.

![Filas criadas](img/02-filas-criadas.png)

## E3. Um consumidor e o produtor
As 20 guias foram geradas. A mensagem inválida (sem `requisicaoId`) é recusada e reaparece a cada 15s, com o `ApproximateReceiveCount` subindo de 1 até 3.

![Produtor](img/03-um-consumidor_1.png)
![Consumidor](img/03-um-consumidor_2.png)

## E4. Dois consumidores dividindo
Com dois consumidores (PIDs diferentes), as mensagens se dividem entre eles; cada mensagem é entregue a apenas um.

![Dois consumidores](img/04-dois-consumidores.png)

## E5. Mensagem inválida na DLQ
Após 3 tentativas falhas, a mensagem inválida sai da fila principal e vai para a DLQ, onde fica isolada sem travar o processamento das demais.

![DLQ](img/05-dlq.png)

Vídeo (até 3 min): a fila no ar, os dois consumidores dividindo as mensagens, e a mensagem inválida voltando pelo visibility timeout e indo para a DLQ.
![Vídeo](video/video_mensageria.mp4)