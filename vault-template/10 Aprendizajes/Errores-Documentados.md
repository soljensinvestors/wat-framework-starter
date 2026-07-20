# Errores Documentados (append-only)

> Cada falla es una oportunidad de hacer el sistema mas fuerte. Aqui se registra
> **que se rompio y como se arreglo de forma permanente**, para que no vuelva a
> pasar. **Solo se agrega al final; no se editan entradas previas.**

## El Loop de Auto-Mejora

1. Identificar que se rompio.
2. Arreglar el tool o el workflow.
3. Verificar que el fix funciona.
4. Actualizar el workflow con el nuevo enfoque.
5. Documentar aqui la solucion permanente.

## Formato de una Entrada

```
### ERROR_[NNN]
- **Fecha:** YYYY-MM-DD
- **Tool / Agente:** que componente fallo
- **Descripcion:** que sintoma se observo
- **Causa raiz:** por que paso realmente (no el sintoma, la causa)
- **Impacto:** que se afecto y que tan grave
- **Fix:** que se hizo para resolverlo ahora
- **Solucion permanente:** cambio que evita que vuelva a ocurrir
- **Donde se documento:** workflow / tool / nota que se actualizo
```

---

## Registro

### ERROR_001
- **Fecha:** 2026-01-20
- **Tool / Agente:** `tools/api_client.py` (ejemplo)
- **Descripcion:** El tool fallaba de forma intermitente con timeout al pedir
  metricas a la plataforma externa.
- **Causa raiz:** Se pedian los datos dia por dia en un loop; la API tiene rate
  limit y a partir de cierto volumen rechazaba las llamadas.
- **Impacto:** El reporte diario quedaba incompleto ~1 de cada 4 corridas.
- **Fix:** Reintentos con backoff exponencial como parche inmediato.
- **Solucion permanente:** Se refactorizo el tool para usar el endpoint batch
  (una sola llamada por rango de fechas), eliminando el problema de raiz.
- **Donde se documento:** `workflows/example_api_report.md` (seccion *Errores
  conocidos y soluciones*) y docstring de `tools/api_client.py`.
