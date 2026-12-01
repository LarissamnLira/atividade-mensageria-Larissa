# Atividade Individual 2 — Mensageria (Rota Vital)

Fila compatível com Amazon SQS, com um produtor e consumidores. O produtor publica pedidos de guia de transporte do Rota Vital; o consumidor valida a **compatibilidade sanguínea ABO/Rh** (a mesma regra da Parte 1 / Atividade 1) e só então confirma a mensagem.

- **Caminho:** A — **ElasticMQ local** (fila SQS-compatível em Docker, sem conta/cartão).
- **Linguagem:** Python 3.12 + boto3.
- **Extra feito:** **DLQ** (fila de mensagens mortas) — a mensagem inválida sai da fila após 3 tentativas.

## Arquivos
- `criar_filas.py` — cria a fila `guias` (VisibilityTimeout=15, maxReceiveCount=3) e a DLQ `guias-dlq`.
- `produtor.py` — publica 20 pedidos válidos + 1 inválido (sem `requisicaoId`).
- `consumidor.py` — retira, valida ABO/Rh e **só apaga depois de processar**.
- `compatibilidade.py` — a regra ABO/Rh reaproveitada.

## Pré-requisitos
- Docker Desktop rodando.
- AWS CLI v2 (opcional, só se for criar a fila pela CLI).
- Python 3.12 e `pip install boto3`.
- No Windows, rodar no **Git Bash** ou **cmd**.

## Como rodar

**1. Subir a fila (deixe este terminal rodando):**
```bash
docker run --rm -p 9324:9324 softwaremill/elasticmq-native
```

**2. Criar as filas (outro terminal, na pasta do projeto):**
```bash
python criar_filas.py
```
Cria a `guias` com visibility timeout de 15s e a DLQ `guias-dlq` (3 tentativas → DLQ).

**3. Um consumidor + o produtor:**
```bash
python consumidor.py      # terminal A (deixe rodando)
python produtor.py        # terminal B
```
As 20 guias são geradas. A mensagem inválida falha, **reaparece a cada 15s** (o `ApproximateReceiveCount` aumenta) e, após **3 tentativas**, vai para a DLQ.

**4. Dois consumidores (divisão do trabalho):**
Pare tudo, rode o produtor de novo e abra **dois** consumidores em terminais separados:
```bash
python consumidor.py      # terminal A (mostra o PID)
python consumidor.py      # terminal B (mostra outro PID)
python produtor.py        # terminal C
```
Cada consumidor mostra o seu **PID**; observe como as mensagens se dividem entre os dois.

**5. Ver a DLQ (opcional):**
```bash
aws sqs receive-message --queue-url http://localhost:9324/000000000000/guias-dlq \
  --endpoint-url http://localhost:9324
```
A mensagem inválida estará lá, fora do loop.

## Perguntas (respostas)

**1. Por que o consumidor só apaga a mensagem depois de processar? E se apagasse antes?**
Porque a mensagem só deve sair da fila quando o trabalho foi concluído com sucesso. Se apagasse **antes** e o processamento falhasse (ou o consumidor caísse no meio), a mensagem estaria perdida — ninguém a reprocessaria. Apagando **depois**, uma falha deixa a mensagem na fila para ser reentregue. É o que garante o "pelo menos uma vez".

**2. Com dois consumidores, como as mensagens se dividiram? A ordem foi mantida? O que o SQS diz sobre ordem nas filas padrão?**
Cada mensagem foi entregue a **apenas um** consumidor (o que a recebe fica com ela "invisível" durante o visibility timeout), então os dois **dividiram o trabalho** — cada um processou um subconjunto. A **ordem não foi mantida**: a documentação do SQS diz que as **filas padrão** fazem entrega com **melhor esforço de ordenação** (best-effort), não garantem ordem. Quem precisa de ordem estrita usa fila **FIFO**.

**3. A fila padrão entrega "pelo menos uma vez" e a mesma mensagem pode chegar duas vezes. O que isso exige do consumidor? Como torná-lo idempotente?**
Exige que o consumidor seja **idempotente**: processar a mesma mensagem duas vezes tem que dar o mesmo resultado, sem efeito duplicado. Eu tornaria idempotente usando o `requisicaoId` como chave: antes de emitir a guia, verifico se já existe guia para aquele `requisicaoId` (ex.: `INSERT ... ON CONFLICT DO NOTHING`, ou um registro de "ids já processados"). Se já foi processada, apenas confirmo/apago sem reemitir.

**4. Explique o visibility timeout com o que viu na mensagem inválida. Para que serve a DLQ?**
Quando um consumidor recebe uma mensagem, ela fica **invisível** para os outros durante o *visibility timeout* (15s aqui). Se o consumidor **apaga**, ela some; se **falha** (como a inválida, que não tem `requisicaoId`), ela não é apagada e, passados os 15s, **volta a ficar visível** e é reentregue — com o `ApproximateReceiveCount` subindo a cada volta. A **DLQ** serve para parar esse loop: após `maxReceiveCount` falhas (3), a mensagem é movida para a fila de mensagens mortas, onde pode ser inspecionada sem travar o processamento das demais.

**5. No Rota Vital, qual a diferença entre o hospital chamar a emissão de guia direto (síncrono) e passar por uma fila (assíncrono)? O que se ganha e o que se perde?**
**Síncrono:** o hospital chama e **espera** a guia na hora. Ganha simplicidade e resposta imediata; perde em acoplamento — se o serviço de emissão estiver lento ou fora do ar, o hospital trava ou recebe erro, e picos de pedidos sobrecarregam tudo de uma vez.
**Assíncrono (fila):** o hospital publica o pedido e segue; um consumidor emite a guia depois. Ganha **desacoplamento e resiliência** — a fila absorve picos (buffer), permite reprocessar em caso de falha e escalar consumidores. Perde em **imediatismo** (a guia não sai no mesmo instante — consistência eventual) e em **complexidade** (precisa de idempotência, monitoramento da fila e tratamento de reentrega/DLQ).

## Uso de IA (PO-CESAR-021 — permitido com declaração)
- **Ferramenta:** Claude (assistente de IA).
- **Finalidade:** rascunhar o produtor, o consumidor, o script de criação das filas (com DLQ), reaproveitar a regra ABO/Rh e redigir o README.
- **Validação:** testei a regra ABO/Rh localmente (O-→AB+ compatível; A+→O+ e O+→O- incompatíveis; tipo inválido → erro) e executei o fluxo completo no ElasticMQ — divisão entre dois consumidores, reentrega da mensagem inválida pelo visibility timeout e ida para a DLQ após 3 tentativas —, tudo registrado em `evidencias/`. Nenhuma credencial real foi usada (o ElasticMQ aceita chaves falsas).
