# Loomis Head Guide — Handoff 2026-12-11

Este documento es para el siguiente chat/agente. Resume el estado real del proyecto
después de la migración al disco Share, lo que está cerrado, lo que falta validar y
dónde están las cosas. El detalle histórico está en `CHANGELOG.md` y
`docs/ARCHITECTURE.md`.

## Dónde está

- **Proyecto:** `/mnt/shared/krita-plugins/projects/loomis-head-guide`
  (antes `~/proyectos/loomis-head-guide`; el original se movió).
- **Plugin instalado en Krita:** `~/.var/app/org.kde.krita/data/krita/pykrita/loomis_head`
  → versión **0.7.13**, backups `.bak-0.7.13-<fecha>` (2 ficheros: `features_dialog.py`,
  `__init__.py`), `.bak-0.7.12-…` (18 ficheros) y anteriores.
- **Repo git:** main en `bed0baf` (0.7.13 publicada + test QAM); la release **0.7.15**
  vive en la rama **`fase/release-0.7.15`**, worktree `/tmp/opencode/loomis-release`,
  partiendo de `fase/6b-move` (`c5ee6fc`). Incluye el merge del PR #1, F2 y los dos
  arreglos de la pestaña Mover (sin push).
- **Release pública:** **0.7.13** (`loomis-head-guide-0.7.13.zip` + `.patch` +
  `RELEASE-NOTES-0.7.13.md`); 0.7.3–0.7.14 son builds locales. El paquete **0.7.15** ya
  está generado en `release/` y verificado en automático; falta la comprobación manual en
  Krita real y las acciones salientes (push, PR, publicación), que hace el orquestador.

## Estado 0.7.15 (rama `fase/release-0.7.15`, paquete generado)

Release **0.7.15** sobre 0.7.13: layout compacto del PR #1, optimización F2 y los dos
arreglos de la pestaña Mover. Worktree `/tmp/opencode/loomis-release` (parte de
`fase/6b-move`, `c5ee6fc`). **Sin push, sin instalar, sin publicar**; las acciones
salientes (push, PR, foro) las hace el orquestador.

- **Crash del cuaternión**: `euclid.py::Quaternion.get_angle_axis` satura
  `w = max(-1.0, min(1.0, self.w))` antes de `acos`/`sqrt`. Reproduce el
  `ValueError: math domain error` al rotar con X=-7, Y=-180, Z=-180.
- **Cabeza fuera del lienzo al mover desde la pestaña Mover**: el plugin captura
  `N = absoluteTransformation ∘ transformation⁻¹` antes de borrar los shapes, normaliza
  los nuevos con `N` (para que su local vuelva a la base `B`) y usa `N ∘ D ∘ B` como total
  para el X/Y visible. `N` no se persiste en `guides.json` (vive en el `.kra`).
- **Migración 0.7.13 → 0.7.15**: `loomis_head/test_migration_compat.py` reproduce el
  layout de Flatpak (`loomis_head/` estado, `pykrita/loomis_head/` código) en un
  `XDG_DATA_HOME` temporal, siembra `guides.json`/`settings.json`/`presets.json` con la
  forma 0.7.13 y comprueba carga sin excepción, presets/ajustes/guías restaurados,
  `layerTransform` leído como delta, cero claves persistidas nuevas y que el instalador no
  toca el estado. **6 OK**.
- **Paquete**: `release/loomis-head-guide-0.7.15.zip` (37 entradas; solo `loomis_head/` y
  `loomis_head.desktop`, sin `.bak`/`__pycache__`/`.pyc` ni estado) y
  `release/loomis-head-guide-0.7.15.patch` (39 ficheros, +10720/−412, sin `release/` ni
  `docs/media/`). Patch: `git apply --check -p1` OK sobre export limpio de `b8a762d` y
  **160 OK** tras aplicar.
- **Tests**: `test_generator` + `test_asaro` → **160 OK** (83 + 77); UI offscreen → **16
  OK**; migración → **6 OK**; `py_compile` OK.
- **Docs**: `release/RELEASE-NOTES-0.7.15.md` (con *Actualizar desde 0.7.13*),
  `release/UPSTREAM-DIFF-0.7.15.md`, `release/README.md`, `README.md` y
  `release/PR-1-COMMENT.md` (borrador en inglés, sin publicar).
- **Gate manual pendiente**: mover/rotar/escalar con la pestaña Mover y redibujar en un
  lienzo a 300 ppp, más el slider de rotación en ±180, antes de publicar.

## Estado 0.7.14 (build local, absorbida por 0.7.15)

Plugin Krita 5.3.5 + PyQt5, con shim PyQt6. 6 pestañas: Ajustes, Mover, Guías, Rasgos,
Pelo y **Library** (al final). 0.7.14 = 0.7.13 + el layout compacto del **PR #1 de
gusdeyw** y la optimización del cráneo **F2**, más estas correcciones de diseño:

- **`Aplicar al lienzo` fijo**: `saveButton` sale del grid de Library y va a ancho completo
  en el bloque fijo, bajo la fila **Vista**; la acción queda visible sin abrir pestañas.
- **Library 2×2**: `resetButton`/`resetPositionButton` en la fila 0 y
  `resetSettingsButton` ocupando las dos columnas de la fila 1. Conexiones intactas.
- **Mínimo honesto**: `DOCKER_MIN_WIDTH/HEIGHT = 320/340`, pero el suelo real lo pone el
  layout del `.ui`: **361 × 373 px** medidos offscreen con fuente de 9 pt. No se promete
  240×300. Las 6 pestañas piden 494 px, así que por debajo de ~494 la barra usa scroll y
  Library sigue siendo alcanzable.
- **Rendimiento del cráneo (F2, integrada y verificada)**: `_circle_on_plane` fusiona la
  aritmética de `Vector3` con el mismo orden IEEE. 480/480 SVG Loomis y 32/32 Asaro
  byte-idénticos; p95 flatpak rasgos+pelo 512 de 14.85 a 9.44 ms (−36.5%) y base 512 de
  8.72 a 5.82 ms (−33.3%). `loomis_head/bench_build_svg.py` reproducible (fuera de
  discovery).
- **Tests:** `test_ui_offscreen.py` pasa **16 OK** en el flatpak (12 previos + 4 de
  0.7.14: Apply fuera de tabs, mínimo compacto, acciones de Library y scroll a 361 px).
  `test_generator` + `test_asaro`: **153 OK**. `python3 -m py_compile *.py`: OK.

**Gate manual antes de publicar:** este contenido está absorbido por la 0.7.15; el gate
manual vigente es el de la sección 0.7.15 (pestaña Mover, slider ±180, redibujo a 300 ppp).
No instalar 0.7.14 en `~/.var/app/.../pykrita` hasta pasar el gate.

## Estado actual (0.7.13 publicada)

Plugin Krita 5.3.4 + PyQt5, con shim PyQt6. 5 pestañas: Ajustes, Mover, Guías,
Rasgos, Pelo. 0.7.13 = 0.7.12 + la fila "Mostrar" de Rasgos en grid (mínimo del panel
678 → 458 px a 520) y sus 2 tests nuevos.

Cerrado:

- **Asaro real:** malla decimada del OBJ `Asaro_high.obj` (`asaro_mesh.py`) y retopo
  limpio quad-dominante (`asaro_clean_mesh.py`, 122/242/272 caras). Boca, oreja con
  concha, cuello/base, `show_neck`, `show_planes`, `show_edges`, `shade_planes`,
  `detail` 0/1/2.
- **Licencia:** código GPL-3.0-only; mallas Asaro **CC BY 4.0** con atribución
  (`LICENSE-ASSETS.md`, `CREDITS.md`, README). Fuente: “Asaro-head” de **ivan4akir**
  (Sketchfab); “Simple Asaro Head” de **fabianoaraujo** se descartó; diseño original
  de **John Asaro**. La malla limpia es un derivado con modificaciones (decimación/
  retopo) y no se relicencia como GPL.
- **Pivote invisible:** centro del cráneo; `position_x/y` es el pivote. Marcador
  `loomis-pivot` en la capa.
- **Move/Transform manual:** 0.7.10 captura la **base** de los shapes
  (`Shape.transformation()`), guarda el **delta** del Move y lo reaplica una sola vez
  (`total = delta ∘ base`); un delta identidad **no toca** los shapes. El X/Y visible
  es la transformación total aplicada al pivote, convertida de unidades de capa (pt)
  a píxeles de documento (factor 0.24 en el caso del usuario).
- **Persistencia:** `guides.json → transform` y `head.layerTransform` guardan el delta
  con `transformIsDelta`; los absolutos de 0.7.8/0.7.9 se migran una vez. La última
  posición manual sobrevive a cerrar/reabrir.
- **Cabeza cortada al rotar/mover (0.7.11):** los shapes y `content.svg` eran correctos,
  pero Krita no reinvalidaba la caché/proyección de la capa vectorial al borrar y
  reimportar el SVG en la misma pasada: `mergedimage.png` del `.kra` salía cortado por una
  línea vertical (bbox x 1008..1178 en vez de 1008..1279) y el lienzo no se arreglaba hasta
  reabrir. `_force_layer_rerender()` limpia la caché con el toggle de
  `setAntialiased()` (se deja como estaba) y llama a `Document.refreshProjection()` tras el
  delta; la línea `draw` de `pivot.log` acaba en `rerender=aa=…,refresh=…`.
- **Delay:** input `Retardo` 50–5000 ms (default 500) bajo Vista; el canvas solo
  redibuja tras la inactividad; la preview del docker va en vivo. `redrawDelay` en
  `settings.json`.
- **Revisión de código (0.7.9):** corregidos los HIGH A (X/Y con matriz completa),
  B (JSON malformado no aborta Krita) y C (transform guardado con shapes a identidad);
  y los MEDIUM D–G/L8–L15 (delay mínimo, doble conexión X/Y, `positionUnit` píxeles,
  `OSError` en presets, logs con rotación, settings debounce, sliders negativos,
  renombrado de guías, color duplicado, shim `QPointF/QSpinBox/QTransform`, regex de
  color, backup Grimorio).
- **Tests:** `python3 -m unittest test_generator test_asaro` → **153 OK**
  (76 generador + 77 Asaro). `test_ui_offscreen.py` → **11 OK** en el flatpak
  (PyQt5; 9 previos + 2 de 0.7.13: panel de Rasgos ≤500 px a 520 y flags conectados); en host
  sin PyQt5 se salta. El UI test y `test_generator` en el **mismo proceso** con el stub
  de `krita` chocan (pre-existente): ejecutar el UI aparte.
- **Compatibilidad con Grimorio de Color 0.7.0 (0.7.12):** `_write_head_to_grimorio()`
  conserva el modo del fichero (0600 del `mkstemp` del Grimorio) en el JSON y en su
  `.loomis.bak`, y **fusiona** el `head` previo con el nuevo para no perder claves
  desconocidas (legacy de luz, claves futuras). QA: 110/110 PASS; E2E sobre copia del
  JSON real 10/10.
- **Logs:** `init.log`, `setup.log` y `pivot.log` en
  `~/.var/app/org.kde.krita/data/krita/loomis_head/`; rotan a `.1`.
  `pivot.log` registra `base=`, `delta=`, `total=`, `marker=`, `visible=` y, en las líneas
  `draw`, `rerender=aa=…,refresh=…`.

## Lo que falta (gate manual de 0.7.15 en Krita real)

El gate de layout sigue en `GATE-MANUAL-0.7.14.md` (instalar con `install_f1_test.sh`,
361 px, 520 px, 320×340, persistencia y `--restore`), más los dos checks nuevos de 0.7.15:

1. **Pestaña Mover**: mover/rotar/escalar la capa entera y redibujar (cambiar un slider) en
   un lienzo a 300 ppp. La cabeza debe quedar completa, en el sitio, y el X/Y del docker
   debe coincidir con el "Position" de Krita. Repetir tras guardar/cerrar/reabrir el `.kra`.
2. **Slider de rotación**: llevarlo a ±180 con X/Y/Z extremos; no debe aparecer
   `ValueError: math domain error` y la preview debe seguir respondiendo.

Además, sigue vigente lo heredado de 0.7.13: el docker a su ancho normal (~520 px)
recortaba por la derecha la pestaña Rasgos: la fila "Mostrar" pedía 678 px y el
`QScrollArea` del `.ui` oculta la barra horizontal. Ya va en grid de 2 columnas (mínimo
medido 458 px en offscreen), pero falta verlo en el docker real:

1. Abrir el docker sin ensanchar: pestaña **Rasgos** → la fila "Mostrar" debe verse entera
   en 2–3 líneas (Ojos/Cejas, Nariz/Orejas, Curva de boca), sin recorte a la derecha.
2. Marcar/desmarcar cada flag y comprobar que la cabeza cambia (conexiones intactas).
3. Estrechar el docker a ~400 px: solo debe aparecer scroll **vertical**; si algo se
   recorta, adjuntar el ancho y una captura.

**Validar en Krita real la caché/proyección de la capa vectorial (0.7.12).** Los shapes y
`content.svg` estaban bien, pero `mergedimage.png` del `.kra` salía cortado por una línea
vertical y el lienzo no se arreglaba hasta reabrir el documento.
`_force_layer_rerender()` lo corrige (toggle de `setAntialiased()` + `refreshProjection()`
tras reaplicar el delta), pero no se ha podido probar con un `.kra` real desde este
entorno. Prueba, con Krita **reiniciado** para cargar 0.7.15:

1. Rotar (X/Y/Z) y mover con Move/Transform (A→B): la cabeza debe quedar **completa**, sin
   corte vertical, y el X/Y del docker debe coincidir con el “Position” de Krita.
2. Cambiar de modelo/sexo/tipo (B→C): no debe desaparecer ni quedar cortada.
3. Guardar, cerrar y reabrir el `.kra`: el Move debe conservarse y la cabeza seguir
   completa (mirar también `mergedimage.png` del `.kra`, que es lo que pinta Krita).
4. Si falla, adjunta `~/.var/app/org.kde.krita/data/krita/loomis_head/pivot.log` y los
   X/Y de A/B/C. Las líneas `draw` acaban en `rerender=aa=…,refresh=…`: si sale
   `refresh=0` la API no llegó a llamarse en esa build de Krita.

El ZIP/patch 0.7.15 ya están generados y verificados (`APPLY_CHECK_OK`, 160 OK, 16 UI
offscreen, 6 de migración). Queda esta validación manual en Krita real; después, las
acciones salientes.

## Comandos útiles

```bash
cd /tmp/opencode/loomis-release/loomis_head
python3 -m unittest test_generator test_asaro          # 160 (83 + 77)
python3 -m py_compile *.py

# Tests offscreen en el flatpak de Krita (PyQt5): UI y migracion
flatpak run --env=QT_QPA_PLATFORM=offscreen --env=QT_QPA_PLATFORMTHEME= \
  --command=python3 --filesystem=home --filesystem=/tmp \
  org.kde.krita /tmp/opencode/loomis-release/loomis_head/test_ui_offscreen.py       # 16
flatpak run --env=QT_QPA_PLATFORM=offscreen --env=QT_QPA_PLATFORMTHEME= \
  --command=python3 --filesystem=home --filesystem=/tmp \
  org.kde.krita /tmp/opencode/loomis-release/loomis_head/test_migration_compat.py  # 6

# Instalación local (si hace falta; solo escribe en pykrita, no en loomis_head/)
cp -r loomis_head/* ~/.var/app/org.kde.krita/data/krita/pykrita/loomis_head/
```

## Qué NO tocar / qué no hacer

- La release 0.7.13 ya está publicada; si se detecta un fallo en la validación manual, se
  corrige y se publica como 0.7.14 (no se reescribe el ZIP ya subido).
- No vuelvas a poner la fila "Mostrar" de Rasgos en un `QHBoxLayout` (o en 3 columnas en
  español): el mínimo sube a 678/535 px y el docker a 520 recorta por la derecha, porque
  el scroll del `.ui` oculta la barra horizontal. Lo cubre
  `test_features_panel_cabe_en_520`.
- No escribas el head con `target["head"] = data` ni sin `chmod`: se pierden las claves
  que Loomis no conoce y el JSON baja a 0644 (lo cubren los tests de 0.7.12).
- No sustituyas `_force_layer_rerender()` por `refreshProjection()` sola: sin el toggle de
  `setAntialiased()` no se limpia la caché de la capa y el corte vertical del lienzo
  vuelve. Es la caché de la capa, no solo la proyección.
- No refactorices el `loomis_head_plugin.py` de ~100 KB en el mismo cambio que el bug;
  la revisión lo desaconseja.
- No cachees la preview ni toques `copy.deepcopy` sin medir: el coste es ~0.01 ms;
  el coste real es `build_svg`/`QSvgRenderer` (1–3 ms).
- No cambies `_capture_manual_transform` a “el shape más grande” sin test; el contrato
  es transformación más común, marcador excluido.
- No toques `asaro_mesh.py`/`asaro_clean_mesh.py` datos sin actualizar `CREDITS.md`/
  `LICENSE-ASSETS.md`; la malla es CC BY 4.0 y derivada.
- No metas luz/sombra direccional en Loomis; se retiró a propósito (0.6.1). El
  `shade_planes` de Asaro es relleno neutro por orientación, no una luz.
- No publiques `asaro_mesh.py`/`asaro_clean_mesh.py` sin la atribución CC BY.

## Siguientes pasos (después de validar)

1. Gate manual en Krita real de 0.7.14 (`GATE-MANUAL-0.7.14.md`, sección anterior).
2. Krita 6/PyQt6 smoke test (shim `qt_compat`; no hay Krita 6 instalado).
3. Asaro: perfil/cranium/oreja siguen siendo low-poly; el retopo limpio está en 242
   caras; un pulido fino es opcional.
4. Bridgman/elipsoide solo-cráneo: extras opcionales.
5. Asistentes de perspectiva nativos: bloqueados en Python (C++).
6. Grimorio de Color: el bloque `head` es opaco; `LOOMIS-0.6.1.md` en
   `~/proyectos/grimorio-color/docs/` sigue siendo el handoff de integración
   (Grimorio 0.7.0 verificado). El proyecto Loomis movido no cambia el JSON.

## Historial resumido

- 0.5.0 fork, 0.6.0 proporciones/guías/Reilly (sin luz), 0.6.1 sexo/cuenca/ceja,
  0.7.2 release pública con retopo exacto, 0.7.4 pivote, 0.7.5 delay, 0.7.6 layer/log,
  0.7.7 reset (regresión), 0.7.8 transform manual (regresión), 0.7.9 revisión,
  0.7.10 base+delta (fix de la regresión), 0.7.11 caché/proyección de la capa vectorial
  (cabeza cortada al rotar/mover), 0.7.12 compatibilidad con Grimorio 0.7.0 (modo 0600
  y head fusionado), 0.7.13 fila "Mostrar" de Rasgos en grid (recorte a 520 px).
