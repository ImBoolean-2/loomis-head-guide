# SPDX-FileCopyrightText: 2026 imboolean
# SPDX-License-Identifier: GPL-3.0-only

"""Compatibilidad de migracion 0.7.13 -> 0.7.15, sin Krita real.

Monta el docker 0.7.15 igual que ``test_ui_offscreen.py`` (PyQt5 del flatpak
de Krita + stub de ``krita``) sobre un ``XDG_DATA_HOME`` temporal que imita la
instalacion de Flatpak::

    <tmp>/data/krita/loomis_head/            estado del plugin (guides,
                                             settings, presets, logs)
    <tmp>/data/krita/pykrita/loomis_head/    codigo del plugin

El estado vive **al lado** de ``pykrita``, no dentro: importar un ZIP que solo
trae ``loomis_head/`` y ``loomis_head.desktop`` no puede pisarlo.

Los tres ficheros de estado se siembran con la forma exacta que escribe la
0.7.13 (comprobada contra el codigo de ``loomis_head.bak-0.7.13-*`` y un estado
real instalado) y se comprueba que la 0.7.15 los carga sin perder nada ni
anadir claves, y que no los reescribe al construirse.

Ejecutar dentro del flatpak de Krita, desde la raiz del repo::

    flatpak run --env=QT_QPA_PLATFORM=offscreen --env=QT_QPA_PLATFORMTHEME= \\
        --command=python3 --filesystem=home --filesystem=/tmp org.kde.krita \\
        loomis_head/test_migration_compat.py

Sin PyQt5/PyQt6 (host normal) todo el modulo se salta con ``SkipTest``.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Layout de Flatpak: el estado cuelga de AppDataLocation, el codigo de pykrita.
# Se fija ANTES de crear el QApplication para que QStandardPaths lo lea.
DATA_ROOT = Path(tempfile.mkdtemp(prefix="loomis-migrate-")) / "data" / "krita"
STATE_DIR = DATA_ROOT / "loomis_head"
CODE_DIR = DATA_ROOT / "pykrita" / "loomis_head"
os.environ["XDG_DATA_HOME"] = str(DATA_ROOT)

DOC_PATH = "/tmp/loomis-migration-0.7.13.kra"
DOC_WIDTH = 2000
DOC_HEIGHT = 2000

# Claves de ``LoomisHead3D.to_dict()`` en 0.7.13. Es el contrato persistido del
# estado de una cabeza: si 0.7.15 anadiese una clave, este test falla.
STATE_KEYS_0_7_13 = {
    "version", "generator", "model", "scale", "positionX", "positionY",
    "rotation", "sideCut", "faceAge", "chinWidth", "cranium", "jawTaper",
    "cheek", "faceWidth", "jawDrop", "foreheadHeight", "jawAngle",
    "craniumWidth", "craniumHeight", "cheekboneHeight", "chinSharpness",
    "headSex", "browRidge", "eyeSocketDepth", "eyeSocketSize", "showEyeSocket",
    "cheekFullness", "showRhythm", "rhythmStrength", "showFeatures", "showHair",
    "hairLine", "hairArch", "hairTilt", "hairPart", "hairPartPos",
    "hairTexture", "useZoneColors", "browLine", "eyeLine", "noseLine",
    "mouthLine", "eyeGap", "eyeSize", "noseLength", "noseWidth", "earSize",
    "earHeight", "mouthWidth", "mouthCurve", "browHeight", "showEyes",
    "showNose", "showEars", "showMouth", "showBrows", "showFace",
    "showBrowGuide", "showEyeGuide", "showNoseGuide", "showMouthGuide",
    "showArrow", "showSilhouette", "showSideRims", "showSideCross",
    "frontStroke", "backStroke", "strokeColor",
}
# Claves de cada preset guardado (``_capture_preset``).
PRESET_EXTRA_KEYS = {"positionUnit", "layerTransform", "transformIsDelta"}
# Claves de cada entrada de ``guides.json`` (``_save_doc_state``).
GUIDE_ENTRY_KEYS = {"name", "state", "transform", "transformIsDelta", "models", "center"}


def _qt_binding():
    try:  # Krita 5.x
        from PyQt5 import QtWidgets

        return QtWidgets
    except ImportError:
        pass
    try:  # Krita 6.x
        from PyQt6 import QtWidgets

        return QtWidgets
    except ImportError:
        raise unittest.SkipTest(
            "PyQt5/PyQt6 no disponible: ejecutar en el flatpak de Krita"
        )


def _install_krita_stub(qtw):
    """Instala un ``krita`` minimo si no existe (fuera de Krita no lo hay)."""
    try:
        import krita  # noqa: F401

        return
    except ImportError:
        pass

    class DockWidget(qtw.QWidget):
        def __init__(self, *args, **kwargs):
            super().__init__()
            self._widget = None

        def setWidget(self, widget):
            self._widget = widget
            widget.setParent(self)
            layout = self.layout() or qtw.QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(widget)

        def widget(self):
            return self._widget

    class Extension:
        def __init__(self, parent=None):
            self.parent = parent

    class DockWidgetFactory:
        def __init__(self, *args, **kwargs):
            self.args = args

    class DockWidgetFactoryBase:
        class DockPosition:
            DockRight = 1

    class _Krita:
        @staticmethod
        def instance():
            return types.SimpleNamespace(
                activeDocument=lambda: None,
                addExtension=lambda *args, **kwargs: None,
                addDockWidgetFactory=lambda *args, **kwargs: None,
            )

    module = types.ModuleType("krita")
    module.DockWidget = DockWidget
    module.Extension = Extension
    module.DockWidgetFactory = DockWidgetFactory
    module.DockWidgetFactoryBase = DockWidgetFactoryBase
    module.Krita = _Krita
    sys.modules["krita"] = module


def _load():
    qtw = _qt_binding()
    _install_krita_stub(qtw)
    app = qtw.QApplication.instance() or qtw.QApplication([])
    from loomis_head import loomis_head_plugin, qt_compat
    from loomis_head.models import create_model

    return qt_compat, app, loomis_head_plugin, create_model


class _FakeLayer:
    """Capa vectorial minima: sin shapes, sin bounds, con nombre."""

    def __init__(self, name):
        self._name = name
        self._parent = None

    def name(self):
        return self._name

    def setName(self, name):
        self._name = name

    def shapes(self):
        return []

    def childNodes(self):
        return []

    def parentNode(self):
        return self._parent

    def bounds(self):
        return None

    def position(self):
        return None


class _FakeRoot:
    def __init__(self, layers):
        self._layers = list(layers)

    def childNodes(self):
        return list(self._layers)

    def removeChildNode(self, layer):
        if layer in self._layers:
            self._layers.remove(layer)

    def addChildNode(self, layer, above=None):
        self._layers.append(layer)


class _FakeDoc:
    def __init__(self, layers, path=DOC_PATH, width=DOC_WIDTH, height=DOC_HEIGHT):
        self._path = path
        self._width = width
        self._height = height
        self.root = _FakeRoot(layers)
        for layer in layers:
            layer._parent = self.root
        self.active = None

    def fileName(self):
        return self._path

    def rootNode(self):
        return self.root

    def width(self):
        return self._width

    def height(self):
        return self._height

    def setActiveNode(self, layer):
        self.active = layer

    def createVectorLayer(self, name):
        layer = _FakeLayer(name)
        layer._parent = self.root
        return layer


class MigrationCompatTests(unittest.TestCase):
    """0.7.13 -> 0.7.15: estado en su sitio, se lee igual y no se reescribe."""

    @classmethod
    def setUpClass(cls):
        qt_compat, app, plugin, create_model = _load()
        cls.qt_compat, cls.app, cls.plugin = qt_compat, app, plugin
        cls.create_model = staticmethod(create_model)

    def setUp(self):
        if STATE_DIR.exists():
            shutil.rmtree(STATE_DIR)
        STATE_DIR.mkdir(parents=True)
        self.fixture = self._write_0_7_13_state()
        self.docker = None
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        docker = self.docker
        if docker is None:
            return
        try:
            docker.position_sync_timer.stop()
            docker._redraw_timer.stop()
            docker._state_timer.stop()
            docker.hide()
            docker.deleteLater()
            self.app.processEvents()
        except (AttributeError, RuntimeError):
            pass

    def _model_state(self, model_id="loomis", scale=0.4, x=0.4, y=0.6):
        state = self.create_model(model_id).to_dict()
        state["scale"] = scale
        state["positionX"] = x
        state["positionY"] = y
        state["positionUnit"] = "normalized"
        return state

    def _write_0_7_13_state(self):
        """Escribe guides/settings/presets con la forma exacta de la 0.7.13."""
        guides = {
            "version": 1,
            "documents": {
                DOC_PATH: {
                    "active": 1,
                    "guides": [
                        {
                            "name": "Loomis Head 1",
                            "state": self._model_state(scale=0.31, x=0.25, y=0.35),
                            "transform": [1.0, 0.0, 0.0, 1.0, 12.5, -7.25],
                            "transformIsDelta": True,
                            "models": {"asaro": self._model_state("asaro")},
                            "center": [0.25, 0.35],
                        },
                        {
                            "name": "Loomis Head 2",
                            "state": self._model_state(scale=0.5, x=0.75, y=0.8),
                            "transform": [1.0, 0.0, 0.0, 1.0, 0.0, 0.0],
                            "transformIsDelta": True,
                            "models": {},
                            "center": [0.75, 0.8],
                        },
                    ],
                }
            },
        }
        preset = self._model_state(scale=0.62, x=0.5, y=0.5)
        preset["layerTransform"] = [1.0, 0.0, 0.0, 1.0, 40.0, -20.0]
        preset["transformIsDelta"] = True
        presets = {
            "version": 1,
            "presets": {"Kai 0.7.13": preset},
            "characters": {"kai-marquez": dict(preset)},
        }
        settings = {"language": "es", "redrawDelay": 700}

        payloads = {
            STATE_DIR / "guides.json": guides,
            STATE_DIR / "presets.json": presets,
            STATE_DIR / "settings.json": settings,
        }
        for path, data in payloads.items():
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return {
            "guides": guides,
            "presets": presets,
            "settings": settings,
            "bytes": {path: path.read_bytes() for path in payloads},
        }

    def _make_docker(self):
        self.docker = self.plugin.LoomisProportionsDocker()
        return self.docker

    # -- 1. Rutas: el estado es hermano de pykrita, no parte del codigo ----

    def test_state_lives_beside_code_not_inside_it(self):
        docker = self._make_docker()
        guides_path = docker._guides_state_path()
        self.assertEqual(guides_path, STATE_DIR / "guides.json")
        self.assertEqual(guides_path.parent, STATE_DIR)
        self.assertEqual(STATE_DIR.parent, DATA_ROOT)
        self.assertNotIn("pykrita", guides_path.parts)
        self.assertNotIn(str(CODE_DIR), str(guides_path))
        for path in (
            docker._settings_path(),
            docker._preset_path(),
            docker._pivot_log_path(),
        ):
            self.assertEqual(path.parent, STATE_DIR, f"{path} fuera del estado")
        self.assertNotEqual(docker._grimorio_file().parent, STATE_DIR)

    def test_installer_replaces_code_and_keeps_state(self):
        """Importar el ZIP solo escribe en pykrita; el estado queda intacto."""
        if CODE_DIR.exists():
            shutil.rmtree(CODE_DIR)
        CODE_DIR.parent.mkdir(parents=True, exist_ok=True)
        before = {path: path.read_bytes() for path in STATE_DIR.glob("*.json")}
        # El ZIP trae ``loomis_head/`` + ``loomis_head.desktop`` en la raiz.
        shutil.copytree(
            ROOT / "loomis_head",
            CODE_DIR,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        shutil.copy2(ROOT / "loomis_head.desktop", CODE_DIR.parent / "loomis_head.desktop")
        after = {path: path.read_bytes() for path in STATE_DIR.glob("*.json")}
        self.assertEqual(before, after)
        version = (CODE_DIR / "__init__.py").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(version, '__version__ = "0.7.15"')

    # -- 2. Carga de settings/presets sin reset ni claves nuevas ----------

    def test_0_7_13_settings_and_presets_load(self):
        docker = self._make_docker()
        # settings.json se lee tal cual: ni claves nuevas ni valores perdidos.
        self.assertEqual(docker._settings, self.fixture["settings"])
        self.assertEqual(docker._redraw_timer.interval(), 700)
        self.assertEqual(docker.tabs.tabText(0), "Ajustes")  # language aplicado
        # presets y personajes cargados.
        self.assertIn("Kai 0.7.13", docker._presets["presets"])
        self.assertIn("kai-marquez", docker._presets["characters"])
        # Construir el docker no reescribe ningun fichero de estado.
        for path, data in self.fixture["bytes"].items():
            self.assertEqual(path.read_bytes(), data, f"{path.name} reescrito al cargar")

    def test_no_new_persisted_keys(self):
        docker = self._make_docker()
        state = self.create_model("loomis").to_dict()
        self.assertEqual(set(state), STATE_KEYS_0_7_13)
        self.assertEqual(set(self.fixture["guides"]["documents"][DOC_PATH]["guides"][0]["state"]),
                         STATE_KEYS_0_7_13 | {"positionUnit"})
        # Un preset nuevo (sin documento) usa las mismas claves que 0.7.13.
        captured = docker._capture_preset()
        self.assertEqual(set(captured), STATE_KEYS_0_7_13 | PRESET_EXTRA_KEYS)
        self.assertIs(captured["transformIsDelta"], True)
        # Y una entrada de guides.json no gana claves al guardarse.
        for entry in self.fixture["guides"]["documents"][DOC_PATH]["guides"]:
            self.assertEqual(set(entry), GUIDE_ENTRY_KEYS)
        self.assertEqual(set(self.fixture["guides"]), {"version", "documents"})

    def test_0_7_13_preset_layer_transform_still_read(self):
        docker = self._make_docker()
        preset = self.fixture["presets"]["presets"]["Kai 0.7.13"]
        docker.apply_preset(dict(preset))
        self.assertEqual(docker._manual_transform, (1.0, 0.0, 0.0, 1.0, 40.0, -20.0))
        self.assertAlmostEqual(docker.loomis_head.scale, 0.62)
        self.assertEqual(docker.loomis_head.to_dict()["model"], "loomis")

    # -- 3. Restauracion real de guias desde guides.json -------------------

    def test_0_7_13_guides_restore_without_reset(self):
        docker = self._make_docker()
        layers = [_FakeLayer("Loomis Head 1"), _FakeLayer("Loomis Head 2")]
        doc = _FakeDoc(layers)
        docker._sync_document(doc)

        self.assertEqual([guide.name for guide in docker.guides],
                         ["Loomis Head 1", "Loomis Head 2"])
        self.assertEqual(docker.active_index, 1)
        first, second = docker.guides
        self.assertAlmostEqual(first.model.scale, 0.31)
        self.assertAlmostEqual(first.model.position_x, 0.25 * DOC_WIDTH)
        self.assertAlmostEqual(first.model.position_y, 0.35 * DOC_HEIGHT)
        self.assertAlmostEqual(second.model.scale, 0.5)
        self.assertEqual(first.manual_transform, (1.0, 0.0, 0.0, 1.0, 12.5, -7.25))
        self.assertEqual(second.manual_transform, (1.0, 0.0, 0.0, 1.0, 0.0, 0.0))
        self.assertIn("asaro", first.model_states)

        # Lo que el docker volco sigue teniendo la forma y los valores 0.7.13.
        saved = json.loads((STATE_DIR / "guides.json").read_text(encoding="utf-8"))
        self.assertEqual(set(saved), {"version", "documents"})
        self.assertEqual(saved["version"], 1)
        entry = saved["documents"][DOC_PATH]
        self.assertEqual(entry["active"], 1)
        self.assertEqual([item["name"] for item in entry["guides"]],
                         ["Loomis Head 1", "Loomis Head 2"])
        restored = entry["guides"][0]
        self.assertEqual(set(restored), GUIDE_ENTRY_KEYS)
        self.assertEqual(restored["transform"], [1.0, 0.0, 0.0, 1.0, 12.5, -7.25])
        self.assertIs(restored["transformIsDelta"], True)
        self.assertEqual(set(restored["state"]), STATE_KEYS_0_7_13 | {"positionUnit"})
        self.assertAlmostEqual(restored["state"]["scale"], 0.31)
        self.assertAlmostEqual(restored["state"]["positionX"], 0.25)
        self.assertIn("asaro", restored["models"])
        # settings/presets no se tocan al restaurar guias.
        self.assertEqual((STATE_DIR / "settings.json").read_bytes(),
                         self.fixture["bytes"][STATE_DIR / "settings.json"])
        self.assertEqual((STATE_DIR / "presets.json").read_bytes(),
                         self.fixture["bytes"][STATE_DIR / "presets.json"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
