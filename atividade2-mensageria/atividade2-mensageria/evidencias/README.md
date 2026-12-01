# Evidências — Mensageria (ElasticMQ local)

Capturar os prints:

- [ ] ElasticMQ no ar (`docker run ... elasticmq-native`) — `01-elasticmq-no-ar.png`
- [ ] `python criar_filas.py` criando `guias` + `guias-dlq` — `02-filas-criadas.png`
- [ ] 1 consumidor + produtor: as 20 guias geradas; a inválida reaparecendo com `ApproximateReceiveCount` subindo — `03-um-consumidor.png`
- [ ] **Dois consumidores** com PIDs diferentes dividindo as mensagens — `04-dois-consumidores.png`
- [ ] Mensagem inválida indo para a **DLQ** após 3 tentativas (receive-message na guias-dlq) — `05-dlq.png`

Vídeo (até 3 min): a fila no ar, os dois consumidores dividindo as mensagens, e a mensagem inválida voltando (e indo para a DLQ).
