import importlib.util
import json
import math
from pathlib import Path
import struct
import sys

import numpy as np


MODULE_PATH = Path(__file__).parents[1] / "src" / "atc_theory_audit.py"
SPEC = importlib.util.spec_from_file_location("atc_theory_audit", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
sys.modules["atc_theory_audit"] = MODULE


def test_alpha_schedule_stays_inside_budget():
    result = MODULE.c1_audit()
    assert all(row["within_budget"] for row in result["alpha_allocation"].values())
    assert result["weakened_threshold_failure_probability"] > .05


def test_equal_partition_is_exhaustively_optimal_for_small_instances():
    result = MODULE.c2_audit()
    assert len(result["exhaustive_partition_cells"]) > 20
    assert len(result["cosine_prior_fisher_cells"]) == 9
    assert result["minimum_rate_ratio"] > 0.5


def test_snr_algebra_and_wrong_mixture_control():
    result = MODULE.c3_audit()
    assert result["wrong_mixture_control_failures"] > 0
    assert result["conditional_fixed_restart_samples"] > 0


def test_nab_reference_and_baseline_ordering():
    csv_path = Path(__file__).parents[2] / "upstream" / "NAB" / "data" / "realAWSCloudwatch" / "ec2_cpu_utilization_ac20cd.csv"
    if not csv_path.exists():
        import pytest
        pytest.skip("upstream NAB data not checked out")
    nab_spec = importlib.util.spec_from_file_location(
        "verify_nab", Path(__file__).parents[1] / "src" / "verify_nab.py"
    )
    assert nab_spec and nab_spec.loader
    nab = importlib.util.module_from_spec(nab_spec)
    nab_spec.loader.exec_module(nab)
    result = nab.verify(csv_path)
    assert result["sliding_over_atc"] > 1
    assert result["discount_over_atc"] > result["sliding_over_atc"]


def test_figure3_parser_requires_all_full_scale_rows(tmp_path):
    figure_spec = importlib.util.spec_from_file_location(
        "verify_figure3_evidence", Path(__file__).parents[1] / "src" / "verify_figure3_evidence.py"
    )
    assert figure_spec and figure_spec.loader
    figure = importlib.util.module_from_spec(figure_spec)
    figure_spec.loader.exec_module(figure)
    rows = []
    for label, scale in [("ATC algorithm", 50.0), ("Efficient ATC", 52.0)]:
        for horizon in sorted(figure.HORIZONS):
            rows.append(f"[md] {label:<52s} T={horizon:6d}  mean={scale * math.log(horizon):10.3f}  SE=   0.100")
    log = tmp_path / "figure3.log"
    log.write_text("\n".join(rows))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc",
        "commands": {"figure3": "--algos exact geom_ends --n-mc 5000 --T-list 600 1200 2400 4800 7000 9000"},
    }))
    result = figure.verify(log, manifest)
    assert result["n_rows"] == 12


def test_manifest_verifier_rejects_hash_mismatch(tmp_path):
    manifest_spec = importlib.util.spec_from_file_location(
        "verify_manifest", Path(__file__).parents[1] / "src" / "verify_manifest.py"
    )
    assert manifest_spec and manifest_spec.loader
    verifier = importlib.util.module_from_spec(manifest_spec)
    manifest_spec.loader.exec_module(verifier)
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    payload = evidence / "payload.txt"
    payload.write_text("correct")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"files": [{
        "path": "payload.txt", "bytes": 7, "sha256": verifier.sha256(payload),
    }]}))
    assert verifier.verify(evidence, manifest)["verified_files"] == 1
    payload.write_text("tampered")
    try:
        verifier.verify(evidence, manifest)
    except AssertionError as error:
        assert "mismatch" in str(error)
    else:
        raise AssertionError("tampered manifest payload unexpectedly passed")


def test_nab_source_provenance_requires_full_command_and_plots(tmp_path):
    source_spec = importlib.util.spec_from_file_location(
        "verify_nab_source_evidence", Path(__file__).parents[1] / "src" / "verify_nab_source_evidence.py"
    )
    assert source_spec and source_spec.loader
    source = importlib.util.module_from_spec(source_spec)
    source_spec.loader.exec_module(source)
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs/nab_full_source.log").write_text("[exit=0; elapsed_seconds=1.0]\n")
    for relative in source.REQUIRED_PLOTS:
        plot = tmp_path / relative
        plot.parent.mkdir(parents=True, exist_ok=True)
        plot.write_bytes(
            source.PNG_SIGNATURE
            + struct.pack(">I", 13)
            + b"IHDR"
            + struct.pack(">IIBBBBB", 1280, 800, 8, 2, 0, 0, 0)
        )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "source_revision": source.REVISION,
        "commands": {"nab": " ".join(source.REQUIRED_COMMAND_TOKENS)},
    }))
    result = source.verify(tmp_path, manifest)
    assert result["required_plot_count"] == 3


def test_clean_room_figure3_algorithms_match_pinned_source_on_fixed_draw():
    upstream_file = Path(__file__).parents[2] / "upstream" / "icml" / "atc_scaling_scenarios_dense_adver.py"
    if not upstream_file.exists():
        import pytest
        pytest.skip("upstream source not checked out")
    bridge_spec = importlib.util.spec_from_file_location(
        "verify_figure3_independent", Path(__file__).parents[1] / "src" / "verify_figure3_independent.py"
    )
    assert bridge_spec and bridge_spec.loader
    bridge = importlib.util.module_from_spec(bridge_spec)
    bridge_spec.loader.exec_module(bridge)
    upstream_dir = str(Path(__file__).parents[2] / "upstream" / "icml")
    sys.path.insert(0, upstream_dir)
    try:
        import atc_scaling_scenarios_dense_adver as upstream
        for horizon, seed in [(600, 18), (1200, 29)]:
            observations = bridge.md_mean(horizon) + np.random.default_rng(seed).standard_normal(horizon)
            for variant, split_fn in [("exact", upstream.candidate_splits_all), ("geom_ends", lambda r, t: upstream.candidate_splits_geom_ends(r, t, base=2.0, include_midpoint=True))]:
                theirs = upstream.atc_run(observations, sigma=1.0, alpha=.05, split_fn=split_fn, gamma_fn=upstream.gamma_paper)
                ours, alarms = bridge.run_atc(observations, variant)
                assert alarms == theirs["alarms"]
                assert np.allclose(ours, theirs["hatmu"], rtol=0.0, atol=2e-13)
    finally:
        sys.path.remove(upstream_dir)


def test_full_source_bundle_gate_requires_all_three_verifiers(tmp_path):
    source_dir = str(Path(__file__).parents[1] / "src")
    sys.path.insert(0, source_dir)
    try:
        import verify_full_source_bundle as full
        import verify_nab_source_evidence as nab_source
        import verify_manifest
        rows = []
        for label, scale in [("ATC algorithm", 50.0), ("Efficient ATC", 52.0)]:
            for horizon in sorted({600, 1200, 2400, 4800, 7000, 9000}):
                rows.append(f"[md] {label:<52s} T={horizon:6d}  mean={scale * math.log(horizon):10.3f}  SE=   0.100")
        (tmp_path / "logs").mkdir()
        (tmp_path / "logs/figure3_full_source.log").write_text("\n".join(rows) + "\n[exit=0; elapsed_seconds=1.0]\n")
        (tmp_path / "logs/nab_full_source.log").write_text("[exit=0; elapsed_seconds=1.0]\n")
        for relative in nab_source.REQUIRED_PLOTS:
            plot = tmp_path / relative
            plot.parent.mkdir(parents=True, exist_ok=True)
            plot.write_bytes(nab_source.PNG_SIGNATURE + struct.pack(">I", 13) + b"IHDR" + struct.pack(">IIBBBBB", 1280, 800, 8, 2, 0, 0, 0))
        files = []
        for path in sorted(tmp_path.rglob("*")):
            if path.is_file():
                files.append({"path": str(path.relative_to(tmp_path)), "bytes": path.stat().st_size, "sha256": verify_manifest.sha256(path)})
        manifest = tmp_path / "manifest.json"
        manifest.write_text(json.dumps({
            "source_revision": "dec89de28ab566f407b9ead6a4797cee221d5bcc",
            "commands": {
                "figure3": "--algos exact geom_ends --n-mc 5000 --T-list 600 1200 2400 4800 7000 9000",
                "nab": " ".join(nab_source.REQUIRED_COMMAND_TOKENS),
            },
            "files": files,
        }))
        result = full.verify(tmp_path, manifest)
        assert result["manifest"]["verified_files"] == len(files)
        assert result["figure3"]["n_rows"] == 12
        assert result["nab_source"]["required_plot_count"] == 3
    finally:
        sys.path.remove(source_dir)


def test_cleanroom_full_gate_requires_hash_bound_full_scale_rows(tmp_path):
    source_dir = str(Path(__file__).parents[1] / "src")
    sys.path.insert(0, source_dir)
    try:
        import verify_cleanroom_full_evidence as cleanroom
        import verify_manifest
        rows = []
        for variant, scale in [("exact", 50.0), ("geom_ends", 52.0)]:
            for horizon in sorted(cleanroom.HORIZONS):
                rows.append({"variant": variant, "T": horizon, "n_mc": 5000, "mean_regret": scale * math.log(horizon), "se": .1})
        (tmp_path / "logs").mkdir()
        (tmp_path / "cleanroom_source.py").write_text("# source\n" + "x" * 1200)
        (tmp_path / "logs/figure3_full_cleanroom.log").write_text("\n".join(
            f"[md] Clean-room {row['variant']} T={row['T']} mean={row['mean_regret']:.12g} SE={row['se']:.12g}" for row in rows
        ))
        fits = {variant: {"slope": scale, "intercept": 0., "r2": .99} for variant, scale in [("exact", 50.0), ("geom_ends", 52.0)]}
        (tmp_path / "figure3_full_cleanroom.json").write_text(json.dumps({
            "scope": "independent clean-room full-scale 5000-MC Figure-3 replication", "rows": rows, "fits": fits,
        }))
        files = [{"path": str(path.relative_to(tmp_path)), "bytes": path.stat().st_size, "sha256": verify_manifest.sha256(path)} for path in sorted(tmp_path.rglob("*")) if path.is_file()]
        manifest = tmp_path / "manifest.json"
        manifest.write_text(json.dumps({
            "source_revision_reference": cleanroom.REVISION,
            "command": "clean-room exact+geom_ends, n_mc=5000, T=600 1200 2400 4800 7000 9000, scenario=md, seed=314159",
            "files": files,
        }))
        result = cleanroom.verify(tmp_path, manifest)
        assert result["n_rows"] == 12
    finally:
        sys.path.remove(source_dir)
