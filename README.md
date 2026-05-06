# Pico y Placa — Django MVT

Consulta si un vehículo puede circular según la regla de Pico y Placa de Ecuador.

## Cómo correrlo local

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Crear y aplicar migraciones
python manage.py makemigrations
python manage.py migrate

# 3. Levantar servidor
python manage.py runserver
```

Abre http://127.0.0.1:8000/ en tu navegador.

## Cómo testear

```bash
python manage.py test
```

## Ejemplos curl para la API

```bash
# No circula
curl -X POST http://127.0.0.1:8000/api/check/ \
  -H "Content-Type: application/json" \
  -d '{"plate":"PBA-1234","date":"2026-05-05","time":"08:30"}'

# Sí circula (fin de semana)
curl -X POST http://127.0.0.1:8000/api/check/ \
  -H "Content-Type: application/json" \
  -d '{"plate":"PBA-1231","date":"2026-05-09","time":"08:30"}'
```

## Decisiones técnicas

1. **Lógica Desacoplada**: La lógica de negocio pura está aislada en `services.py` y es 100% testeable sin depender del framework, cumpliendo el principio de Responsabilidad Única.

2. **Zona horaria**: Usamos `America/Guayaquil` en `settings.py`. Todas las comparaciones de hora se hacen en hora local.

3. **Fines de semana y límites horarios**: No hay restricción los sábados y domingos. Los intervalos de restricción son cerrado-abierto: `[07:00, 09:30)` y `[16:00, 19:30)`. Esto significa que a las `07:00` exactas no circula, pero a las `09:30` exactas sí circula.

4. **Formato de placa**: Se normaliza eliminando guiones y espacios, pasando a mayúsculas. Se aceptan formatos como `ABC-1234`, `abc1234` y `ABC 1234`.

## Deploy

El proyecto incluye un `Procfile` listo para Render o Railway:

```bash
# Render / Railway detectan automáticamente el Procfile
web: gunicorn pico_placa.wsgi
```
