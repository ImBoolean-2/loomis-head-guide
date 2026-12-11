# Loomis Head Guide 0.7.15 — notas de la versión

Build de release sobre 0.7.13. Reúne el layout compacto del PR #1, la optimización del
cráneo (F2) y dos correcciones de la pestaña Mover, con compatibilidad total del estado
guardado.

- **Plugin:** `loomis_head/` + `loomis_head.desktop`
- **Instalación:** Krita → *Herramientas → Scripts → Importar plugin de Python* → elegir
  el ZIP → reiniciar Krita. El docker aparece en *Ajustes → Docker → Guía de cabezas Loomis*.
- **Requisitos:** Krita 5.3 o superior (medido en 5.3.5, Flatpak, PyQt5). Krita 6 / PyQt6
  está soportado por el *shim* `qt_compat.py`, pero no se ha probado en un Krita 6 real.
- **Licencia:** GPL-3.0-only. La malla Asaro es un derivado **CC BY 4.0** (ver *Créditos*).
- **Estado:** verificación automática completa y validado por el operador en Krita real
  (rotación ±180, pestaña Mover y layout 361/520).

---

## Actualizar desde 0.7.13

La actualización no requiere reconfigurar nada.

- **El estado vive fuera del código.** En Flatpak, los datos están en
  `~/.var/app/org.kde.krita/data/krita/loomis_head/` (`guides.json`, `settings.json`,
  `presets.json` y los logs) y el código en
  `~/.var/app/org.kde.krita/data/krita/pykrita/loomis_head/`. Son carpetas **hermanas**.
- **El ZIP solo reemplaza el código.** Contiene `loomis_head/` y `loomis_head.desktop`;
  no incluye ni escribe ninguno de los ficheros de estado.
- **Sin claves nuevas ni cambios de esquema.** `guides.json` conserva `transform`,
  `transformIsDelta`, `models` y `center`; el estado de cada cabeza conserva
  `positionX/positionY`, `positionUnit`, rotación, parámetros y `layerTransform`; los
  presets conservan `layerTransform` y `transformIsDelta`. El idioma y el Delay
  (`redrawDelay`) se leen igual.
- **Qué se conserva:** presets con nombre, presets por personaje, cabezas exportadas,
  idioma, Delay, posición manual y estado por documento.

Pasos:

1. Importar `loomis-head-guide-0.7.15.zip` con *Herramientas → Scripts → Importar plugin
   de Python*.
2. Reiniciar Krita.
3. Abrir el docker: los presets, ajustes y posiciones siguen ahí.

Ante cualquier duda, copiar `loomis_head/` a un backup antes de actualizar y restaurarla
después. El plugin nunca escribe dentro de `pykrita/`.

La compatibilidad está cubierta por `loomis_head/test_migration_compat.py`, que siembra un
estado con la forma exacta de la 0.7.13, construye el docker 0.7.15 y comprueba que carga
sin excepción, sin perder guías, presets ni ajustes, sin añadir claves y sin reescribir los
ficheros al arrancar.

---

## 1. Diseño y UI

- **Layout compacto (PR #1):** seis pestañas —Ajustes, Mover, Guías, Rasgos, Pelo y
  **Library** al final—, para no mover los índices existentes. El preview 3D usa un rango
  **140–240 px** y crece si hay sitio.
- **Mínimo real:** el suelo lo impone el layout del `.ui`, **361 × 373 px** medidos
  offscreen con fuente de 9 pt. `setMinimumSize` pide 320 × 340. No se promete 240×300: por
  debajo del mínimo el contenido se recorta.
- **Pestañas estrechas:** las seis pestañas piden 494 px; a 361 px la barra usa scroll y
  **Library** sigue siendo alcanzable.
- **`Aplicar al lienzo` fijo:** el botón sale de Library y queda a ancho completo en el
  bloque fijo, bajo la fila **Vista**, visible sin abrir pestañas.
- **Library 2×2:** los tres resets se reparten en dos filas (`resetButton` y
  `resetPositionButton` arriba; `resetSettingsButton` a dos columnas abajo).
- **Rasgos a 361 y 520 px:** la fila *Mostrar* se reparte en 2–3 líneas y deja de
  recortarse por la derecha; a 520 px cabe entera.

## 2. Rendimiento

- **F2 — `_circle_on_plane`:** la aritmética de `Vector3` se fusiona componente a
  componente conservando el orden IEEE. La geometría no cambia.
- **Salida byte-idéntica:** 480/480 SVG de Loomis y 32/32 de Asaro, en la matriz de 5
  rotaciones × samples 64/256/512 × 2 tamaños × 16 flags.
- **p95 en Flatpak:** rasgos+pelo 512 de **14.85 a 9.44 ms** (−36.5%); base 512 de
  **8.72 a 5.82 ms** (−33.3%).
- **Bench reproducible:** `loomis_head/bench_build_svg.py` imprime p50/p95 sin entrar en el
  discovery de `unittest`.

## 3. Correcciones

- **Clamp del cuaternión:** `Quaternion.get_angle_axis` satura `w` a `[-1, 1]` antes de
  `acos`/`sqrt`. Un `w = ±(1 + ε)` por error de coma flotante lanzaba
  `ValueError: math domain error` al mover el slider de rotación cerca de ±180. Ahora
  devuelve ángulo y eje finitos.
- **Composición `N∘D∘B` en el redraw:** al mover o transformar la capa entera, el
  desplazamiento vive en la transformación del nodo `N`, no en la local de los shapes. El
  redraw captura `N`, normaliza los shapes nuevos y aplica `N ∘ D ∘ B`; el X/Y del docker
  usa ese total. Mover desde la pestaña Mover ya no devuelve la cabeza a la posición
  anterior ni la saca del lienzo. `N` no se persiste: Krita lo guarda en el `.kra` y se
  re-deriva al abrir.
- **Tests de regresión:** clamp con `w = ±1.0000000000000002`, ángulos cerca de ±180 y
  secuencias de draw con transformación de nodo (move, rotación, escala, combinación,
  `D ≠ I` previo y `N` identidad).

## 4. Compatibilidad

- Sin cambios de esquema en `guides.json`, `settings.json`, `presets.json` ni en el JSON de
  cabeza.
- 0.7.13 → 0.7.15 conserva ajustes, presets, cabezas y posiciones manuales.
- El modo standalone y la integración con Grimorio de Color no cambian: se sigue
  escribiendo solo el bloque `head`, con su `.loomis.bak`, conservando el modo 0600 y las
  claves desconocidas.
- Krita 5.3.5 / PyQt5 verificado; Krita 6 / PyQt6 implementado por el shim, sin probar en
  real.

## 5. Verificación

- `python3 -m unittest test_generator test_asaro` → **160 OK** (83 generador + 77 Asaro).
- `test_ui_offscreen.py` en el Flatpak de Krita → **16 OK**.
- `test_migration_compat.py` en el mismo Flatpak → **6 OK**.
- `python3 -m py_compile *.py` → OK.
- ZIP verificado con `unzip -l` (sin `.bak`, `__pycache__` ni `.pyc`, sin estado de
  usuario).
- Patch acumulado verificado sobre un export limpio de `b8a762d`: `git apply --check -p1`
  OK y, tras aplicar, **160 OK**.

## 6. Decisiones de producto

- **`Aplicar al lienzo` queda siempre visible.** Es la acción final del flujo de dibujo y
  no debe depender de abrir una pestaña.
- **No se promete un mínimo de 240×300.** El mínimo publicado es el real del layout
  (361×373 px); prometer menos solo produce recortes.
- **La compatibilidad manda.** Una actualización no puede obligar a reconfigurar presets,
  cabezas o ajustes.
- **No se rompe el flujo en pantalla única.** El layout compacto y el scroll de pestañas
  están pensados para convivir con otros dockers, sin esconder controles ni acciones.

## 7. Créditos

- **PR #1 (layout compacto y recomendaciones/fixes de UI):** gusdeyw.
- Original **Loomis Head Generator**: lm0ss (2025), GPL-3.0.
- **Loomis Method Head Guide**: Nedeljko Umjetnik (2026).
- Este fork y sus mejoras: **imboolean** (2026).
- Revisión y crítica del equipo de desarrollo.
- **Malla Asaro:** diseño de **John Asaro**; derivado de “Asaro-head” de **ivan4akir**
  (CC BY 4.0); decimación y retopo con modificaciones, sin relicenciar como GPL.

## 8. Archivos

- `loomis-head-guide-0.7.15.zip` — paquete instalable (solo `loomis_head/` y
  `loomis_head.desktop`).
- `loomis-head-guide-0.7.15.patch` — diff acumulado desde `b8a762d` (0.5.0), sin
  `release/` ni `docs/media/`.
- `UPSTREAM-DIFF-0.7.15.md` — resumen del diff y cómo aplicarlo.
