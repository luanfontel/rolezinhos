# Carrossel 11 a 13/12/2026, pronto pra publicar

Feito no Mac em 10/12/2026 e revisado pelo dono. Pra publicar no computador que tem o `agente/.env`:

```
git pull
mkdir -p agente/saida/2026-12-12
cp agente/prontos/2026-12-12/* agente/saida/2026-12-12/
python agente/publicar.py --semana 2026-12-12 --publicar --so-simular
python agente/publicar.py --semana 2026-12-12 --aprovar
python agente/publicar.py --semana 2026-12-12 --publicar
```

No Windows, troque `mkdir -p` e `cp` por `mkdir` e `copy agente\prontos\2026-12-12\* agente\saida\2026-12-12\`.
