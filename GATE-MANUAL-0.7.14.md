# Gate manual — Loomis Head Guide 0.7.14

Checklist para el operador. Build de prueba: rama `fase/1-pr1`, worktree
`/tmp/opencode/loomis-f1`. **No publicar ni generar ZIP/patch hasta cerrar esto.**

- [ ] Cerrar Krita por completo.
- [ ] Ejecutar el instalador desde el worktree:

  ```bash
  cd /tmp/opencode/loomis-f1
  ./install_f1_test.sh
  ```

  Anotar la ruta del backup que imprime y la versión instalada (debe decir
  **0.7.14**). Si Krita estaba abierto, el script aborta sin tocar nada.
- [ ] Abrir Krita y el docker **Loomis Head Guide**.

## A ~361 px de ancho (suelo real ~361 × 373)

Estrechar el docker hasta ~361 px. El mínimo del `.ui` es 361 × 373; por debajo
el contenido se comprime/recorta.

- [ ] Se ven **6 pestañas**: Ajustes, Mover, Guías, Rasgos, Pelo, **Library**.
- [ ] La barra de pestañas usa **scroll** (flechas) y **Library** es la última y
      se alcanza sin recortes.
- [ ] **Aplicar al lienzo** está visible en el bloque fijo, bajo Vista, a ancho
      completo, **sin abrir ninguna pestaña**.
- [ ] Pulsar **Aplicar al lienzo** y comprobar que la cabeza se vuelca al lienzo.
- [ ] En **Library**: los resets están en 2×2 (Reset Rotation / Reset Position
      arriba; Reset Settings a lo ancho abajo), Delay y presets funcionan y se ven.
- [ ] Los tres resets responden: rotación vuelve a 0, posición se recentra,
      ajustes vuelven a sus valores por defecto.
- [ ] Cambiar de pestaña y volver: Settings/Move/Guides/Hair no se recortan. En
      **Rasgos** el contenido mide ~458–470 px y el viewport ~347 px con el scroll
      horizontal desactivado, así que **se recorta por la derecha**: documentar el
      ancho y qué queda cortado. Es una **limitación conocida** que abordará F5, no
      un OK.

## A ~520 px de ancho

- [ ] Las 6 pestañas **caben sin scroll** (la barra pide 494 px < 520).
- [ ] **Rasgos cabe sin recorte** a 520 px (contenido ~458–470 px < 520).
- [ ] El preview 3D usa **140–240 px según la altura**; a **520 × 720 se queda en
      140 px** (los 240 px exigen ~1448 px de alto), sin recorte.
- [ ] Ninguna fila queda cortada por la derecha (Rasgos incluido).

## A 320 × 340 forzado

- [ ] Forzar el docker a 320 × 340 y **documentar** si algo se recorta o se
      comprime (el suelo real medido es 361 × 373; por debajo se espera recorte).
- [ ] Anotar qué pestaña/control se corta y a qué ancho, si ocurre.

## Persistencia y fallos

- [ ] Rotar/mover, **guardar**, cerrar y reabrir el `.kra`: la posición se
      mantiene y la cabeza sigue completa (sin corte vertical).
- [ ] Si algo falla: captura de pantalla + `pivot.log` de
      `~/.var/app/org.kde.krita/data/krita/loomis_head/pivot.log`, y anotar
      ancho/alto del docker, pestaña y paso exacto.
- [ ] Si hay que revertir: cerrar Krita y ejecutar `./install_f1_test.sh --restore`
      (restaura el backup más reciente y conserva el estado del plugin).

## Criterio de cierre

Todo lo anterior en OK (o desviaciones documentadas y aceptadas) → generar ZIP y
patch 0.7.14, actualizar `release/README.md` y publicar. Si falla el layout, se
corrige en esta rama antes de publicar; no se reescribe la 0.7.13 ya publicada.
