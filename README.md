# log-analyzer-py

Ferramenta de linha de comando em Python que lê um **access log do Nginx** e gera
um resumo rápido para investigar incidentes: quantas requisições, taxa de erro 5xx,
latência p50/p95/p99, IPs e rotas que mais aparecem, e quais rotas mais falham.

Não usa nenhuma dependência externa (só a biblioteca padrão do Python).

## Uso

```bash
python -m log_analyzer samples/access.log
```

```
=== Access log report ===
Requests:        500
Invalid lines:   1
Data sent:       1.26 MB
5xx error rate:  12.20%
Latency p50/p95/p99: 65ms / 468ms / 608ms

Status codes:
  200: 376
  ...

Paths with most 5xx:
      13  /login
  ...
```

Outras opções:

```bash
# saída em JSON (para usar com jq ou outro script)
python -m log_analyzer samples/access.log --json

# lendo do stdin, por exemplo só a última hora de log
tail -n 10000 /var/log/nginx/access.log | python -m log_analyzer -

# retorna exit code 1 se a taxa de 5xx passar de 5% (útil em cron/alertas)
python -m log_analyzer access.log --max-error-rate 0.05
```

## Formato de log esperado

O formato `combined` do Nginx com `$request_time` no final:

```nginx
log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                '$status $body_bytes_sent "$http_referer" '
                '"$http_user_agent" $request_time';
```

Linhas sem o `$request_time` também são aceitas (só ficam fora do cálculo de latência).
Linhas fora do formato são contadas como inválidas e ignoradas.

## Desenvolvimento

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Estrutura

```
log_analyzer/
├── parser.py   # regex + parse de cada linha para um LogEntry
├── stats.py    # contagens, taxa de erro e percentis
└── cli.py      # argparse, saída em texto/JSON e exit codes
samples/access.log   # log de exemplo gerado para testes
```
