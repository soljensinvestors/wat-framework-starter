# log.md — Bitacora de la Operacion (append-only)

> Registro cronologico de lo que pasa en [tu empresa]. **Solo se agrega al final.**
> Nunca edites ni borres entradas previas: el valor de una bitacora es que refleja
> lo que se sabia *en ese momento*.

## Formato

Una linea por entrada:

```
YYYY-MM-DD — TIPO — resumen en una frase
```

**Tipos:**

| Tipo       | Cuando usarlo                                                        |
|------------|---------------------------------------------------------------------|
| `INGEST`   | Se cargaron / importaron datos crudos al vault o a un sistema        |
| `QUERY`    | Se consulto / analizo algo y se saco una conclusion                  |
| `DECISION` | Se tomo una decision de negocio (con su justificacion)              |
| `SYNC`     | Se sincronizo el vault con una fuente externa (Sheets, CRM, banco...)|

**Reglas:**
- Append-only: la entrada nueva va **hasta el final** del archivo.
- Una frase por entrada; si necesitas mas detalle, enlaza a la nota correspondiente.
- Fecha en formato ISO (`YYYY-MM-DD`) para que ordene bien.

---

## Entradas

2026-01-15 — DECISION — Se adopta el framework WAT y se inicializa el vault como segundo cerebro de [tu empresa]. (ejemplo)
