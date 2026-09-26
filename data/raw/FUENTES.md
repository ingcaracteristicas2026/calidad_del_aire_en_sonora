# Fuentes de datos crudos

Generado automáticamente por `python -m src.dataset descargar` el
2026-09-27 01:44. No editar a mano.

---

## 1. Calidad del aire — PROAES

- **Organización:** Procuraduría Ambiental del Estado de Sonora (PROAES)
- **Portal:** https://datos.sonora.gob.mx/dataset/Calidad%20del%20aire
- **Método:** descarga automática vía API CKAN
  (`https://datos.sonora.gob.mx/api/3/action/package_show?id=4a43c8af-fc5c-48a1-b16d-6c6bb02eb84d`)
- **Licencia:** Creative Commons Attribution (http://www.opendefinition.org/licenses/cc-by)
- **Descripción oficial:** Resultados de mediciones de monitoreo de calidad del aire en el Estado de Sonora
- **Frecuencia de actualización declarada:** trimestral
- **Última modificación en el portal:** 2026-01-29
- **Recursos:**
  - Diccionario (CSV): https://datos.sonora.gob.mx/dataset/4a43c8af-fc5c-48a1-b16d-6c6bb02eb84d/resource/dbe6f34a-d9f3-4ae6-8bb7-34e212ecfc44/download/diccionario.csv
  - Mediciones 2024 - 2025 (XLSX): https://datos.sonora.gob.mx/dataset/4a43c8af-fc5c-48a1-b16d-6c6bb02eb84d/resource/886e9ec2-5af0-45ed-856b-613691fc31c8/download/base-de-datos-recorrido-2024-2025-proaes.xlsx
- **Metadatos completos:** `data/raw/calidad_del_aire/metadata.json`
- **Diccionario:** `references/calidad_del_aire/diccionario_calidad_aire.md`
  (el diccionario oficial es `Diccionario.csv`, pero sus descripciones están desfasadas
  respecto a las columnas)

**Explicación propia.** Son mediciones de un equipo **móvil**: se hacen recorridos por
municipio y el sensor registra una lectura **por segundo** con su posición (latitud,
longitud, altitud), variables meteorológicas (temperatura, humedad, presión) y
contaminantes (COV, SO₂, CO, O₃+NO₂, PM1.0, PM2.5, PM10, hidrocarburos inflamables y CO₂).
El periodo va de abril de 2024 a junio de 2025 y cubre 11 municipios, aunque Hermosillo
concentra más del 90% de los registros. La hora está en tiempo local de Sonora (UTC-7).

Particularidades del archivo crudo (se corrigen en `src/procesamiento.py`):
- Varios días de Hermosillo tienen **dos unidades midiendo al mismo tiempo**; sus
  registros vienen uno tras otro, por eso se repiten las marcas de tiempo.
- A partir de la fila 531,500 las fechas traen un carácter invisible (BOM, U+FEFF) y,
  en los recorridos de 2025, la presión viene en pascales en lugar de hectopascales.
- Naco (2024-12-11) tiene un tramo de 4,631 filas con marcas de tiempo corruptas
  (segundos de 60 a 460, minutos que se repiten), que no se pueden recuperar.

| Archivo | Tamaño (MB) | Fecha de descarga | SHA-256 |
|---|---|---|---|
| `data/raw/calidad_del_aire/Diccionario.csv` | 0.0 | 2026-09-27 00:14 | `cff7976f3b697fce…` |
| `data/raw/calidad_del_aire/Mediciones 2024 - 2025.xlsx` | 82.98 | 2026-09-27 00:16 | `6fcaf02418ad785a…` |
