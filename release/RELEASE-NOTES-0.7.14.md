# Loomis Head Guide 0.7.14 — notas de la versión

Build de trabajo sobre la 0.7.13. Integra el **PR #1 de gusdeyw** (layout compacto del
docker) y cierra su jerarquía de acciones: **Aplicar al lienzo** deja de vivir dentro de
la biblioteca y queda siempre visible. **Todavía no está publicada**: falta el gate manual
en Krita real; el ZIP y el patch se generan después.

- **Plugin:** `loomis_head/` + `loomis_head.desktop`
- **Instalación:** Krita → *Herramientas → Scripts → Importar plugin de Python* → elegir
  el ZIP → reiniciar Krita. El docker aparece en *Ajustes → Docker → Guía de cabezas Loomis*.
- **Requisitos:** Krita 5.3 o superior (medido en 5.3.5, flatpak, offscreen). Krita 6 /
  PyQt6 está soportado por el *shim* `qt_compat.py`, pero **no se ha probado**.
- **Licencia:** GPL-3.0-only. La malla Asaro es un derivado **CC BY 4.0** (ver *Créditos*).

---

## 1. Qué cambia

### 1.1 Layout compacto (PR #1, gusdeyw)

El docker pedía más alto del necesario y escondía la biblioteca al final del scroll. Con
el PR:

- La **biblioteca** (presets, Delay y resets) pasa a una sexta pestaña **Library**,
  añadida al final para no mover los índices de Ajustes, Mover, Guías, Rasgos y Pelo.
- El **preview 3D** deja de estar fijo a 240 px: usa un rango **140–240 px** y crece si
  hay sitio.
- El mínimo del preview y del `.ui` baja de **160 a 140 px**.

**Por qué:** el docker tiene que convivir con otros paneles en pantallas pequeñas. Mover
la biblioteca a su propia pestaña quita altura al bloque fijo sin perder ningún control.

### 1.2 `Aplicar al lienzo` fijo, y Library en 2×2

`saveButton` sale del grid de Library y se coloca a **ancho completo en el bloque fijo,
justo debajo de la fila Vista**. En Library quedan los tres resets en un grid 2×2:
`resetButton` y `resetPositionButton` arriba; `resetSettingsButton` ocupa las dos columnas
de abajo.

**Por qué:** aplicar la cabeza al lienzo es la acción final del flujo, no una operación de
biblioteca. Dejarla dentro de la última pestaña obligaba a abrirla para terminar el dibujo.
Las conexiones y el comportamiento de los cuatro botones no cambian.

### 1.3 Mínimo real, medido y documentado

`DOCKER_MIN_WIDTH/HEIGHT` pasa a **320/340**, pero el suelo efectivo lo impone el layout
del `.ui`: **361 × 373 px** medidos offscreen con fuente de 9 pt (antes del cambio,
361 × 338 con Apply dentro de Library). No se promete 240×300: por debajo del mínimo del
layout el contenido se recorta. Las seis pestañas piden **494 px**, así que a 361 px la
barra de pestañas usa **scroll** y Library sigue siendo alcanzable.

### 1.4 Rendimiento del cráneo (F2)

`_circle_on_plane` fusiona la aritmética de `Vector3` componente a componente, con el
mismo orden IEEE y sin cambiar la geometría. La salida es **byte-idéntica**: **480/480**
SVG de Loomis y **32/32** de Asaro (matriz de 5 rotaciones × samples 64/256/512 × 2
tamaños × 16 flags). p95 en el flatpak: rasgos+pelo 512 de **14.85 a 9.44 ms** (−36.5%)
y base 512 de **8.72 a 5.82 ms** (−33.3%). Se añade `loomis_head/bench_build_svg.py`
como bench reproducible; no entra en discovery.

## 2. Tests

- **UI offscreen:** `test_ui_offscreen.py` → **16 OK** en el flatpak de Krita (12 previos
  + 4 nuevos). Se mantienen el test QAM y el de las 6 pestañas.
  - `test_apply_button_fuera_de_tabs`: `saveButton` no es descendiente de `tabs` y se ve
    a 361×400.
  - `test_compact_min_size`: `minimumSizeHint()` ≤ 380 × 420 (mide el suelo real, no un
    número exacto).
  - `test_library_actions_accesibles`: resets, Delay y presets dentro de `library_page`,
    visibles, y los tres resets conectados.
  - `test_tab_bar_scroll_at_min`: 6 pestañas, scroll activo a 361 px y Library en el
    índice 5.
  - El stub de `DockWidget` ahora aloja el `.ui` como hace Krita, para que la visibilidad
    medida sea real.
- **Unitarios:** `python3 -m unittest test_generator test_asaro` → **153 OK**
  (76 generador + 77 Asaro). `python3 -m py_compile *.py` → OK.
- **Bench del cráneo:** `python3 loomis_head/bench_build_svg.py --n 20 --runs 1` imprime
  la tabla de p50/p95 (rasgos+pelo 512, base 512, samples 64 y Asaro detail 2) sin error;
  no forma parte del discovery de `unittest`.

## 3. Pendiente antes de publicar

Gate manual en Krita real, con el docker a ~361 px:

1. La barra de pestañas hace scroll y **Library** es la última y accesible.
2. **Aplicar al lienzo** se ve sin abrir ninguna pestaña y aplica la cabeza.
3. Los tres resets siguen respondiendo; presets y Delay funcionan desde Library.

Después del gate: generar `release/loomis-head-guide-0.7.14.zip` y `.patch`, y actualizar
`release/README.md` y el README raíz.

## 4. Créditos

- **PR #1 (layout compacto):** gusdeyw.
- Original **Loomis Head Generator**: lm0ss (2025), GPL-3.0.
- **Loomis Method Head Guide**: Nedeljko Umjetnik (2026).
- Este fork y sus mejoras: **imboolean** (2026).
- **Malla Asaro:** diseño de **John Asaro**; derivado de “Asaro-head” de **ivan4akir**
  (CC BY 4.0); decimación y retopo con modificaciones, sin relicenciar como GPL.
