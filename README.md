# VIIRS Active Fire Detection — de la anomalía radiométrica al contexto GIS

Pipeline reproducible en Python para descargar, analizar y visualizar detecciones
de fuego activo del sensor **VIIRS** (NASA FIRMS), acompañando la publicación:
*"El satélite no ve un incendio. Detecta una anomalía."*

Incluye un caso real completo: **3.643 detecciones VIIRS reales** del incendio
de Burgohondo (Ávila, Madrid, Toledo — 22 julio a 1 agosto 2026), descargadas
directamente de la API de NASA FIRMS.

![Burgohondo 2026 - detecciones VIIRS reales](output/burgohondo_2026_map.png)

## Estructura del repositorio

| Archivo | Qué hace |
|---|---|
| `fetch_firms_data.py` | Descarga real de detecciones VIIRS vía la [API de área de NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/api/area/) (requiere `MAP_KEY` gratuita) |
| `merge_real_data.py` | Fusiona, deduplica y ordena cronológicamente los CSV descargados por tramos |
| `visualize_real_event.py` | Genera el mapa final a partir de datos VIIRS **reales** |
| `data/burgohondo_2026_municipios.csv` | Municipios de referencia (contexto geográfico verificado, no dato satelital) |

## Caso real: incendio de Burgohondo (Ávila-Madrid-Toledo, 2026)

El mayor incendio forestal registrado en España. Origen en Burgohondo (Sierra
de Gredos, Ávila) el 22 de julio hacia las 13:00h, fusionado días después con
los focos de San Martín de Valdeiglesias (Madrid) y Almorox (Toledo).

### 1. Descargar los datos reales (requiere tu propia MAP_KEY)

La API NRT de área limita cada petición a **5 días** (límite confirmado por el
propio servidor; parte de la documentación pública menciona erróneamente 10).
El episodio duró del 22 de julio al 1-2 de agosto, así que hacen falta tres
descargas con el mismo bbox:

```bash
python fetch_firms_data.py --key TU_MAP_KEY --bbox -5.3,40.0,-4.0,40.6 \
    --source VIIRS_SNPP_NRT --days 5 --date 2026-07-22 --out data/raw_firms_p1.csv

python fetch_firms_data.py --key TU_MAP_KEY --bbox -5.3,40.0,-4.0,40.6 \
    --source VIIRS_SNPP_NRT --days 5 --date 2026-07-27 --out data/raw_firms_p2.csv

python fetch_firms_data.py --key TU_MAP_KEY --bbox -5.3,40.0,-4.0,40.6 \
    --source VIIRS_SNPP_NRT --days 2 --date 2026-08-01 --out data/raw_firms_p3.csv
```

Sustituye `TU_MAP_KEY` por tu clave real, obtenida en 2 minutos en
https://firms.modaps.eosdis.nasa.gov/api/map_key/. Si ya han pasado más de 60
días desde la detección, solicita el archivo histórico en
https://firms.modaps.eosdis.nasa.gov/download/

### 2. Fusionar los tramos

```bash
python merge_real_data.py --inputs data/raw_firms_p1.csv data/raw_firms_p2.csv data/raw_firms_p3.csv \
    --out data/burgohondo_2026_viirs_real.csv
```

### 3. Generar el mapa

```bash
python visualize_real_event.py
```

### Resultado obtenido (ejecución real, 25 agosto 2026)

| Métrica | Valor |
|---|---|
| Detecciones totales | 3.643 |
| Periodo | 2026-07-22 a 2026-08-01 (9 días con detección de 11 posibles) |
| FRP medio | 21,8 MW |
| FRP máximo | 443,6 MW |
| Alta confianza | 497 (14%) |
| Confianza nominal | 2.939 (81%) |
| Baja confianza | 207 (6%) |
| Detección diurna / nocturna | 1.118 / 2.525 |
| Sensor | VIIRS Suomi-NPP |

**Nota de calidad del dato**: 2 de las 3.643 detecciones (23 de julio, baja/
nominal confianza) aparecen aisladas al sur del complejo principal, en
-4,13°/40,18° aprox. VIIRS detecta cualquier anomalía térmica dentro del bbox,
no solo el incendio que estás investigando — probablemente corresponde a otro
foco menor no relacionado. Se deja visible en el mapa en vez de ocultarlo, tal
y como llegó de la API.

**Días sin detección** (27, 29, 31 julio con muy pocas o ninguna detección):
no es un error del pipeline. Puede deberse a cobertura de nubes/humo denso
sobre la zona en el paso del satélite, o a que el frente activo estuviera
fuera del bbox en ese momento. Con solo VIIRS Suomi-NPP tienes 1-2 pasadas al
día; si quieres más densidad temporal, repite la descarga con
`VIIRS_NOAA20_NRT` y `VIIRS_NOAA21_NRT` y fusiona los tres.

### Trazabilidad de los datos de contexto (no satelitales)

| Dato | Fuente |
|---|---|
| Punto de origen y causa (chispas de maquinaria pesada prohibida) | Investigación técnica de SEPRONA / Guardia Civil, con la Brigada de Investigación de Incendios Forestales (BIIF) de la Junta de Castilla y León |
| Municipios evacuados/confinados | Centros de coordinación de emergencias autonómicos (112 Castilla y León, Delegación del Gobierno) |
| ~77.000 ha, perímetro >200 km, ~90.949 evacuados | Servicios de emergencia (UME / Ministerio del Interior) durante la fase activa, recogido por eldiario.es y Euronews |

**Importante**: los ~77.000 ha son la superficie **enclavada dentro del
perímetro** reportada durante la emergencia, no el balance final consolidado.
La evaluación de daños definitiva (EFFIS Damage Assessment / MITECO) se
publica meses después de finalizada la temporada y puede diferir de esta cifra
preliminar. Es la misma distinción metodológica que separa un píxel VIIRS
detectado de una superficie quemada validada — aplicada dos veces.

## Fuentes de datos

- NASA FIRMS / VIIRS Active Fire Product — https://firms.modaps.eosdis.nasa.gov/
- VIIRS 375m Active Fire Product User's Guide (LP DAAC / VNP14IMG)
- Investigación SEPRONA/Guardia Civil y BIIF Castilla y León sobre el origen del incendio de Burgohondo
- Contorno geográfico: [datasets/geo-countries](https://github.com/datasets/geo-countries) (Natural Earth, dominio público)

## Autor

Sergio Romera Martínez — Forest Engineer & GIS Specialist
[LinkedIn](https://www.linkedin.com/in/sromera/) · [GitHub](https://github.com/TrueRomanZe)
