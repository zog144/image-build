"""Exact existing XCB recipe/owner-pin graph; no live package build."""
import ast
import hashlib
import json
import os
from pathlib import Path

import pytest

from zog.image_build.metadata import order
from zog.image_build.recipe_snapshots import materialize

ROOT=Path(__file__).resolve().parents[1]/"project"
PIN_SHA="d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36"
XCB=("check-final","libevdev-final","python-libevdev-final","xorgproto-final",
     "libXau-final","libXdmcp-final","xcb-proto-final","libxcb-final")


def test_exact_xcb_plan_and_runtime_composition_boundary(tmp_path):
    # The frozen portability source lacks the monthly catalogue file.
    # Use the independently pinned historical catalogue, not a reconstructed
    # lock generated from these recipes.
    if not os.environ.get("ZOG_XCB_MONTHLY_PIN"):
        pytest.skip("independently pinned XCB monthly catalogue not supplied")
    pin=Path(os.environ["ZOG_XCB_MONTHLY_PIN"])
    assert hashlib.sha256(pin.read_bytes()).hexdigest()==PIN_SHA
    plan=ast.literal_eval((ROOT/"bootstrap/graphics-xcb.py").read_text())
    staged,packages=materialize(ROOT/"package",plan["stages"],tmp_path/"recipes",
                                pin_date="2026-10-01",monthly_pin_path=pin)
    assert tuple(plan["targets"])==XCB
    assert order(packages,plan["targets"])==XCB
    assert order(packages,["xcb-proto-final"])==("xcb-proto-final",)
    assert order(packages,["libxcb-final"])==XCB
    runtime=order(packages,["libxcb-final"],runtime_only=True)
    assert runtime==("xorgproto-final","libXau-final","libXdmcp-final","libxcb-final")
    assert order(packages,plan["targets"],runtime_only=True)==XCB
    print("XCB_PLAN "+json.dumps(dict(pin_sha256=PIN_SHA,monthly_identity=staged["monthly_identity"],
          minimal_targets=["xcb-proto-final"],libxcb_build_order=list(XCB),
          libxcb_runtime=list(runtime),full_profile_runtime=list(XCB),
          sources={n:list(packages[n].sources) for n in XCB}),sort_keys=True))
    # A normal image composition is exactly the runtime closure of selected
    # targets, not its toolchain root plus those outputs.
    assert "gcc-final" not in runtime and "xcb-proto-final" not in runtime
