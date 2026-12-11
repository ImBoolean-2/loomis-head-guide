#!/usr/bin/env bash
# Instalador de prueba 0.7.14 (F1+F2) para el gate manual en Krita real.
# NO se ejecuta desde el repo: lo lanza el operador con Krita cerrado.
#
#   ./install_f1_test.sh            # backup + instala loomis_head/ del worktree
#   ./install_f1_test.sh --restore  # restaura el backup mas reciente
#
# No toca los datos de estado (~/.var/app/.../krita/loomis_head) ni borra
# backups previos. Cada ejecucion deja un backup nuevo.
set -eu

PYKRITA="$HOME/.var/app/org.kde.krita/data/krita/pykrita"
DEST="$PYKRITA/loomis_head"
SRC="$(cd "$(dirname "$0")" && pwd)/loomis_head"
STAMP="$(date +%Y%m%d-%H%M%S)"

abort_if_krita_running() {
    if pgrep -f "org\.kde\.krita" >/dev/null 2>&1; then
        echo "ERROR: Krita parece estar en ejecucion (pgrep -f org.kde.krita)." >&2
        echo "Cierra Krita por completo y vuelve a ejecutar este script." >&2
        exit 1
    fi
    if command -v flatpak >/dev/null 2>&1 && flatpak ps 2>/dev/null | grep -q "org.kde.krita"; then
        echo "ERROR: flatpak ps muestra org.kde.krita en ejecucion." >&2
        echo "Cierra Krita por completo y vuelve a ejecutar este script." >&2
        exit 1
    fi
}

installed_version() {
    if [ -f "$DEST/__init__.py" ]; then
        sed -n 's/^__version__ *= *"\(.*\)"/\1/p' "$DEST/__init__.py" | head -n 1
    else
        echo "desconocida"
    fi
}

source_version() {
    sed -n 's/^__version__ *= *"\(.*\)"/\1/p' "$SRC/__init__.py" | head -n 1
}

latest_backup() {
    # El nombre lleva <version>-<YYYYmmdd-HHMMSS>; ordenar por nombre evita que
    # `cp -a` (que conserva mtime) haga elegir un backup viejo.
    ls -d "$PYKRITA"/loomis_head.bak-* 2>/dev/null | sort -r | head -n 1 || true
}

do_restore() {
    abort_if_krita_running
    backup="$(latest_backup)"
    if [ -z "$backup" ] || [ ! -d "$backup" ]; then
        echo "ERROR: no hay ningun backup loomis_head.bak-* en $PYKRITA." >&2
        exit 1
    fi
    if [ -d "$DEST" ]; then
        replaced="$PYKRITA/loomis_head.replaced-$STAMP"
        mv "$DEST" "$replaced"
        echo "Version actual movida a: $replaced"
    fi
    cp -a "$backup" "$DEST"
    echo "Restaurado desde: $backup"
    echo "Version instalada: $(installed_version)"
    echo "Datos de estado intactos: $HOME/.var/app/org.kde.krita/data/krita/loomis_head"
}

do_install() {
    abort_if_krita_running
    if [ ! -f "$SRC/__init__.py" ]; then
        echo "ERROR: no encuentro $SRC/__init__.py; ejecuta el script desde el repo." >&2
        exit 1
    fi
    if [ ! -d "$DEST" ]; then
        echo "ERROR: no hay instalacion previa en $DEST." >&2
        echo "Instala antes la 0.7.13 con Krita (Import Python Plugins) o ajusta la ruta." >&2
        exit 1
    fi

    old_version="$(installed_version)"
    backup="$PYKRITA/loomis_head.bak-${old_version}-${STAMP}"
    cp -a "$DEST" "$backup"
    if [ ! -d "$backup" ]; then
        echo "ERROR: el backup no se creo en $backup; no se instala nada." >&2
        exit 1
    fi
    echo "Backup: $backup"

    # cp -a del contenido: no borra ficheros que ya estuvieran en DEST (incluidos
    # .bak locales) y no toca el directorio de estado, que es hermano de DEST.
    cp -a "$SRC/." "$DEST/"
    echo "Instalada version: $(installed_version) (origen: $(source_version))"
    echo "Instalado en: $DEST"
    echo "Datos de estado intactos: $HOME/.var/app/org.kde.krita/data/krita/loomis_head"
    echo "Para revertir: $0 --restore"
}

case "${1:-}" in
    --restore) do_restore ;;
    "") do_install ;;
    *)
        echo "Uso: $0 [--restore]" >&2
        exit 2
        ;;
esac
