# Loomis Head Guide 0.7.15 — notas de la versión

Build de prueba sobre la 0.7.14 (`fase/1-pr1`). Arregla dos fallos reportados en Krita
real y **todavía no está publicada**: falta el gate manual; el ZIP y el patch se generan
después.

- **Plugin:** `loomis_head/` + `loomis_head.desktop`
- **Instalación:** Krita → *Herramientas → Scripts → Importar plugin de Python* → elegir
  el ZIP → reiniciar Krita. El docker aparece en *Ajustes → Docker → Guía de cabezas Loomis*.
- **Requisitos:** Krita 5.3 o superior (medido en 5.3.5, flatpak, offscreen). Krita 6 /
  PyQt6 está soportado por el *shim* `qt_compat.py`, pero **no se ha probado**.
- **Licencia:** GPL-3.0-only. La malla Asaro es un derivado **CC BY 4.0** (ver *Créditos*).

---

## 1. Qué cambia

### 1.1 Crash al mover el slider de rotación

El operador reportó `ValueError: math domain error` en `angle = 2 * math.acos(self.w)`
al mover el slider de rotación con X=-7, Y=-180, Z=-180. Al descomponer la rotación del
trackball, `angles_from_quaternion` obtiene un cuaternión de roll `q_roll` cuyo `w` puede
quedar en `±(1 + ε)` por error de coma flotante. `Quaternion.get_angle_axis` solo
normalizaba cuando `w > 1` y llamaba a `math.acos` sin saturar el valor.

**Arreglo (`euclid.py`):** se satura `w = max(-1.0, min(1.0, self.w))` y se usa ese `w`
tanto en `acos` como en `sqrt(1 - w*w)`. El resto de la lógica no cambia: si `s < 0.001`
se devuelve el eje `(1, 0, 0)`. La firma y el comportamiento normal quedan intactos.

### 1.2 La cabeza desaparecía al mover desde la pestaña Mover

Mover/Transformar la capa entera cambia la transformación del **nodo**: la
`transformation()` local de los shapes no cambia, pero la `absoluteTransformation()` sí
(incluye el nodo `N`). El plugin solo capturaba el delta `D` de las transformaciones
locales, así que `N` se perdía. Además, `addShapesFromSvg` compensa el nodo en el local de
los shapes nuevos (`N⁻¹ ∘ B`), de modo que el redraw devolvía la cabeza a `A`; con el
operador en X=1262, Y=-301 la dejaba fuera del lienzo.

**Arreglo (`loomis_head_plugin.py`):**

- Antes de borrar los shapes se captura `N = absoluteTransformation ∘ transformation⁻¹`
  (marcador `loomis-pivot` si está; si no, el primer shape legible; identidad si no se
  puede leer).
- Tras `addShapesFromSvg` se normaliza cada shape nuevo con `N` por la izquierda para que
  su local vuelva a la base `B` del importador, antes de capturarla. Después se aplica `D`:
  local `D ∘ B`, absoluta `N ∘ D ∘ B`.
- `_total_transform()` pasa a `N ∘ D ∘ B`. `_visible_position` y `_set_visible_position`
  usan ese total: el X/Y del docker muestra `B` y el Move tab mueve a `B`, no a `A`.
- `sync_manual_position` recaptura `N` en cada sondeo y actualiza `_node_transform`. No se
  persiste en `guides.json`: Krita lo guarda en el `.kra` y se re-deriva al abrir.
- `pivot.log` añade `N=` en las líneas `draw`/`sync`. Con `N` y `D` identidad no se llama a
  `setTransformation` (contrato 0.7.10).
- `reset_position` sigue reseteando `D` y la traslación del nodo. Si el nodo tuviera
  rotación o escala, el binding de Krita 5.3.5 no expone getters para invertirlas: el reset
  no las deshace y el siguiente sondeo las recaptura en `N`.

## 2. Tests

- **Unitarios:** `python3 -m unittest test_generator test_asaro` → **160 OK** (antes 153).
  Nuevos:
  - `get_angle_axis` con `w = 1.0000000000000002` y `w = -1.0000000000000002` no lanza y
    devuelve ángulo/eje finitos.
  - `angles_from_quaternion` con `(-7, -180, -180)` y variantes cerca de ±180 devuelve
    valores finitos.
  - Secuencia de draw con transformación de nodo (sin Krita real): move puro,
    `rotateNode`, `scaleNode`, combinación, `D ≠ I` previo y `N` identidad. Se comprueba
    local `D ∘ B`, absoluta `N ∘ D ∘ B` y X/Y visible estable.
- **UI offscreen:** `test_ui_offscreen.py` → **16 OK** en el flatpak (sin cambios).
- **`python3 -m py_compile *.py`** → OK.

## 3. Pendiente antes de publicar

Gate manual en Krita real, con un lienzo a 300 ppp (base del importador 0.24):

1. Mover la cabeza con la pestaña **Mover** y comprobar que no salta ni desaparece, y que
   X/Y muestra la posición visible.
2. Mover el slider de rotación hasta los valores del reporte (-7, -180, -180) y variantes
   cerca de ±180 sin crash.
3. Redibujar tras mover (esperar el Input Delay) y comprobar que la cabeza se queda donde
   está; probar también `reset_position`.

Después del gate: generar `release/loomis-head-guide-0.7.15.zip` y `.patch`, y actualizar
`release/README.md` y el README raíz.

## 4. Créditos

- Original **Loomis Head Generator**: lm0ss (2025), GPL-3.0.
- **Loomis Method Head Guide**: Nedeljko Umjetnik (2026).
- **PR #1 (layout compacto):** gusdeyw.
- Este fork y sus mejoras: **imboolean** (2026).
- **Malla Asaro:** diseño de **John Asaro**; derivado de “Asaro-head” de **ivan4akir**
  (CC BY 4.0); decimación y retopo con modificaciones, sin relicenciar como GPL.
