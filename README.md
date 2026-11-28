# Órbita · web del hackathon

Página de presentación de **Órbita** (Equipo 3 · Oreo, Hackathon EduTech 2026): cobranza escolar y permanencia. Se publica en <https://orbita.school>.

Código del producto: <https://github.com/os-devsec/edutech26-t3-oreo>

**Equipo 3 · Oreo:** Oscar Lara, Gabriel Minda, Diego Ruiz y Carolina Ilguan.

## Qué hay aquí

| Archivo | Qué es |
| --- | --- |
| `index.html` | La página. HTML, CSS y un poco de JavaScript propio, sin librerías: animaciones al bajar, pestañas del panel, el mes que avanza con el scroll y la calculadora del radar. Sin JavaScript se ve completa. Las imágenes, el video y las tipografías están en `assets/`. |
| `plano.html` | La misma página en un solo archivo, sin JavaScript ni animaciones y con todo embebido. Se abre con doble clic. |
| `assets/` | Capturas del panel (WebP), páginas de los reportes PDF, video, tipografías e imagen para compartir el enlace. |
| `src/` | La plantilla y el script que generan los dos HTML. |

## Regenerar

Los dos HTML se generan; no se editan a mano.

```bash
python3 src/build.py ~/ruta/al/repo/del/producto
```

El script lee del repo del producto el workflow 07 exportado de n8n (para dibujarlo) y las cifras del historial de git. Necesita Python 3 con Pillow.

## De dónde sale cada cosa

- **Cifras del problema:** `data/*.csv` del repo del producto (dataset sintético de la organización, CC0).
- **Textos de WhatsApp:** `supabase/colegio/05`, `08` y `16` del repo del producto, copiados tal cual.
- **Fórmula del radar:** `src/docs/radar-permanencia.md` y `src/api/radar_permanencia`.
- **Capturas del panel:** el panel del repo en modo demostración. Familias y pensiones son del dataset; los nombres de representantes y los acuerdos de pago son de ejemplo.
- **Reportes PDF:** `reportes-ejemplo/` del repo del producto. El teléfono de la familia de prueba está tapado en las imágenes.
- **Costos, piloto y precio:** una propuesta para discutir, con precios públicos de lista de noviembre de 2026. No son mediciones.

Todos los datos son sintéticos.
