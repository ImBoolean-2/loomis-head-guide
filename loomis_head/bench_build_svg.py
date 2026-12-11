# SPDX-License-Identifier: GPL-3.0-only
"""Bench reproducible de ``build_svg`` (Loomis base / rasgos+pelo y Asaro).

Mide p50/p95 del build en milisegundos, sin Krita y sin escribir nada en el
repo. Pensado para comparar commits y para correrlo igual en el Python del
sistema y en el runtime del flatpak de Krita::

    python3 loomis_head/bench_build_svg.py
    python3 loomis_head/bench_build_svg.py --n 100 --runs 5

Opciones:
    --n N       muestras por tanda (por defecto 60)
    --runs R    tandas por caso; la tabla muestra cada una y la mediana de
                p50/p95 entre tandas (por defecto 3)
    --warmup W  builds de calentamiento por caso (por defecto 5)
"""

from __future__ import annotations

import argparse
import math
import statistics
import sys
import time
import types
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent
# El paquete real importa krita en __init__.py; aqui solo hay geometria pura.
_pkg = types.ModuleType("loomis_head")
_pkg.__path__ = [str(_HERE)]
sys.modules.setdefault("loomis_head", _pkg)
sys.path.insert(0, str(_REPO))

from loomis_head import asaro as asaro_mod  # noqa: E402
from loomis_head import loomis_head_generator as gen  # noqa: E402
from loomis_head.linalg import quaternion_from_angles  # noqa: E402


def bench(fn, samples: int, warmup: int) -> tuple[float, float]:
    for _ in range(warmup):
        fn()
    times = []
    for _ in range(samples):
        t0 = time.perf_counter()
        fn()
        times.append((time.perf_counter() - t0) * 1000.0)
    times.sort()
    # p95 nearest-rank: rango ceil(0.95*n), indice rango-1 (acotado al ultimo).
    rank = math.ceil(0.95 * len(times)) - 1
    return statistics.median(times), times[min(len(times) - 1, rank)]


def loomis_case(rot: bool, features: bool, hair: bool, size: tuple[int, int], samples: int):
    model = gen.LoomisHead3D()
    model.set_scale(0.4)
    model.set_position_x(size[0] / 2)
    model.set_position_y(size[1] / 2)
    model.set_show_features(features)
    model.set_show_hair(hair)
    if rot:
        model.set_quaternion(quaternion_from_angles(0.7, -0.4, 0.25))
    return lambda: model.build_svg(size[0], size[1], samples=samples)


def positive_int(text: str) -> int:
    """Entero >= 1 para argparse, con error claro en vez de traceback."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"entero positivo esperado, recibido {text!r}")
    if value < 1:
        raise argparse.ArgumentTypeError(f"debe ser >= 1, recibido {value}")
    return value


def asaro_case(detail: int = 2):
    model = asaro_mod.AsaroHead()
    model.set_detail(detail)
    model.set_scale(0.4)
    return lambda: model.build_svg(800, 800)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=positive_int, default=60)
    parser.add_argument("--runs", type=positive_int, default=3)
    parser.add_argument("--warmup", type=int, default=5)
    args = parser.parse_args()

    cases = [
        ("loomis base 512", loomis_case(True, False, False, (800, 800), 512)),
        ("loomis base 64", loomis_case(True, False, False, (800, 800), 64)),
        ("loomis rasgos+pelo 512", loomis_case(True, True, True, (800, 800), 512)),
        ("loomis rasgos+pelo 64", loomis_case(True, True, True, (800, 800), 64)),
        ("asaro detail 2", asaro_case(2)),
    ]

    print(f"python {sys.version.split()[0]} | n={args.n} runs={args.runs} warmup={args.warmup}")
    print("Build 800x800, scale 0.4, rotacion fija (0.7, -0.4, 0.25).")
    print()
    header = "| caso | " + " | ".join(f"run{i + 1} p50/p95" for i in range(args.runs))
    header += " | p50 med | p95 med |"
    print(header)
    print("|---|" + "---:|" * (args.runs + 2))
    for name, fn in cases:
        rows = [bench(fn, args.n, args.warmup) for _ in range(args.runs)]
        cells = " | ".join(f"{p50:.3f} / {p95:.3f}" for p50, p95 in rows)
        p50 = statistics.median(r[0] for r in rows)
        p95 = statistics.median(r[1] for r in rows)
        print(f"| {name} | {cells} | {p50:.3f} | {p95:.3f} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
