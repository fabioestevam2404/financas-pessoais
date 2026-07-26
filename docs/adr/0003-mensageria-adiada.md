# ADR 0003: Mensageria (Kafka/RabbitMQ) adiada para fase futura

## Status
Aceito

## Contexto
O playbook de desenvolvimento menciona mensageria (Kafka/RabbitMQ) como
prática relevante para sistemas distribuídos, incluindo tratamento de
retry, DLQ e idempotência.

## Decisão
Não introduzir Kafka/RabbitMQ no MVP. Notificações (ex: alerta de orçamento
excedido, e-mail de recuperação de senha) usam `BackgroundTasks` do FastAPI.

## Justificativa
- O volume de eventos assíncronos do MVP (notificações pontuais por
  usuário) não justifica a complexidade operacional de rodar e manter um
  broker de mensageria.
- `BackgroundTasks` resolve o caso de uso atual (executar uma tarefa após
  responder a requisição) sem introduzir mais uma peça de infraestrutura.
- Evita a armadilha de "mensageria prematura" — introduzir Kafka/RabbitMQ
  sem um caso de uso real que justifique retry/DLQ é complexidade
  desnecessária nesta fase.

## Consequências
- Se o volume de notificações crescer (ex: milhares de alertas por minuto)
  ou surgir a necessidade de processamento assíncrono mais robusto (retry
  com backoff, DLQ, garantias de entrega), reavaliar a introdução de uma
  fila de mensageria.
- Monitorar a taxa de falhas de `BackgroundTasks` (que não possui retry
  nativo) como sinal de que essa reavaliação é necessária.
