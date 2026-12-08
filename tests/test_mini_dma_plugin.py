from __future__ import annotations

from pathlib import Path
import time

import matplotlib
import numpy as np
import pandas as pd
import pytest
from PyQt6 import QtWidgets

matplotlib.use("Agg", force=True)
import matplotlib.pyplot as plt  # noqa: E402

from plotting.plugins import builtin_plugin_registry
from plotting.plugins.mini_dma import core
from plotting.plugins.mini_dma.mini_dma_plugin import MiniDmaPlugin, TmaPlugin
from plotting.pyplot.window import PyPlotWindow


_APP_REF: QtWidgets.QApplication | None = None


def _ensure_qapp() -> QtWidgets.QApplication:
    global _APP_REF
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication([])
    _APP_REF = app
    return app


def _write_iso_current_run(tmp_path: Path) -> Path:
    run_path = tmp_path / "Ni50Fe27Ga23 12_2 iso-current"
    run_path.mkdir()
    (run_path / "metadata.json").write_text(
        '{'
        '"sample_name": "Ni50Fe27Ga23 12_2 iso-current", '
        '"initial_length_mm": 58.0, '
        '"wire_diameter_mm": 0.02, '
        '"recipe": {"recipe_mode": "constant_current_strain_sweep"}'
        '}',
        encoding="utf-8",
    )
    rows: list[dict[str, float | str | int]] = []
    for current_mA, offset in ((20.0, 0.0), (40.0, 0.12)):
        for index, strain_pct in enumerate((0.0, 0.25, 0.5, 0.75), start=1):
            stress_mpa = 35.0 + offset * 30.0 + strain_pct * 42.0
            rows.append(
                {
                    "elapsed_s": len(rows),
                    "recipe_mode": "constant_current_strain_sweep",
                    "automation_phase": "target_ramp",
                    "automation_target_value": 0.0,
                    "plateau_index": index,
                    "strain_pct": strain_pct + offset,
                    "current_relative_strain_pct": strain_pct,
                    "current_l0_mm": 58.0,
                    "current_relative_position_mm": strain_pct / 100.0 * 58.0,
                    "stress_mpa": stress_mpa,
                    "load_g": 1.0 + strain_pct * 2.0 + offset,
                    "resistance_ohm": 100.0 + current_mA,
                    "current_measured_mA": current_mA,
                    "current_set_mA": current_mA,
                }
            )
    pd.DataFrame(rows).to_csv(run_path / "measurement.csv", index=False)
    return run_path


def _write_short_iso_current_run(tmp_path: Path) -> Path:
    run_path = tmp_path / "Ni46Fe27Ga23Cu2Co2 2_7 iso-current"
    run_path.mkdir()
    (run_path / "metadata.json").write_text(
        '{'
        '"sample_name": "Ni46Fe27Ga23Cu2Co2 2_7 iso-current", '
        '"initial_length_mm": 58.0, '
        '"wire_diameter_mm": 0.02, '
        '"recipe": {"recipe_mode": "constant_current_strain_sweep"}'
        '}',
        encoding="utf-8",
    )
    pd.DataFrame(
        [
            {
                "elapsed_s": 0.0,
                "recipe_mode": "constant_current_strain_sweep",
                "automation_phase": "target_ramp",
                "automation_target_value": 0.0,
                "plateau_index": 1,
                "strain_pct": 0.0,
                "current_relative_strain_pct": 0.0,
                "current_l0_mm": 58.0,
                "current_relative_position_mm": 0.0,
                "stress_mpa": 35.0,
                "load_g": 1.0,
                "resistance_ohm": 120.0,
                "current_measured_mA": 20.0,
                "current_set_mA": 20.0,
            },
            {
                "elapsed_s": 1.0,
                "recipe_mode": "constant_current_strain_sweep",
                "automation_phase": "target_ramp",
                "automation_target_value": 0.0,
                "plateau_index": 2,
                "strain_pct": 0.5,
                "current_relative_strain_pct": 0.5,
                "current_l0_mm": 58.0,
                "current_relative_position_mm": 0.29,
                "stress_mpa": 55.0,
                "load_g": 2.0,
                "resistance_ohm": 121.0,
                "current_measured_mA": 20.0,
                "current_set_mA": 20.0,
            },
        ]
    ).to_csv(run_path / "measurement.csv", index=False)
    return run_path


def _write_current_sweep_with_iso_current_columns(tmp_path: Path) -> Path:
    run_path = tmp_path / "Ni50Fe27Ga23 12_2 iso-stress_run01"
    run_path.mkdir()
    (run_path / "metadata.json").write_text(
        '{'
        '"sample_name": "Ni50Fe27Ga23 12_2 iso-stress", '
        '"initial_length_mm": 58.0, '
        '"wire_diameter_mm": 0.02, '
        '"recipe": {"recipe_mode": "current_sweep_stress"}'
        '}',
        encoding="utf-8",
    )
    rows: list[dict[str, float | str | int]] = []
    for stress_mpa in (50.0, 100.0):
        for current_mA, strain_pct in ((10.0, 0.1), (20.0, 0.3), (30.0, 0.6)):
            rows.append(
                {
                    "elapsed_s": len(rows),
                    "recipe_mode": "current_sweep_stress",
                    "automation_phase": "current",
                    "automation_target_value": stress_mpa,
                    "plateau_index": int(stress_mpa),
                    "strain_pct": strain_pct,
                    "current_relative_strain_pct": strain_pct,
                    "current_l0_mm": 58.0,
                    "current_relative_position_mm": strain_pct / 100.0 * 58.0,
                    "stress_mpa": stress_mpa,
                    "load_g": stress_mpa / 50.0,
                    "resistance_ohm": 100.0 + current_mA,
                    "current_measured_mA": current_mA,
                    "current_set_mA": current_mA,
                }
            )
    pd.DataFrame(rows).to_csv(run_path / "measurement.csv", index=False)
    return run_path


def _write_iso_strain_named_current_sweep(tmp_path: Path) -> Path:
    run_path = tmp_path / "Ni50Fe27Ga23 11_1 iso-strain_run09"
    run_path.mkdir()
    (run_path / "metadata.json").write_text(
        '{'
        '"sample_name": "Ni50Fe27Ga23 11_1 iso-strain", '
        '"initial_length_mm": 58.0, '
        '"wire_diameter_mm": 0.02, '
        '"recipe": {"recipe_mode": "current_sweep_stress"}'
        '}',
        encoding="utf-8",
    )
    rows: list[dict[str, float | str | int]] = []
    for current_mA, strain_pct in ((10.0, 0.1), (20.0, 0.3), (30.0, 0.6)):
        rows.append(
            {
                "elapsed_s": len(rows),
                "recipe_mode": "current_sweep_stress",
                "automation_phase": "current",
                "automation_target_value": 50.0,
                "plateau_index": 50,
                "strain_pct": strain_pct,
                "current_relative_strain_pct": strain_pct,
                "current_l0_mm": 58.0,
                "current_relative_position_mm": strain_pct / 100.0 * 58.0,
                "stress_mpa": 50.0,
                "load_g": 1.0,
                "resistance_ohm": 100.0 + current_mA,
                "current_measured_mA": current_mA,
                "current_set_mA": current_mA,
            }
        )
    pd.DataFrame(rows).to_csv(run_path / "measurement.csv", index=False)
    return run_path


def _write_minimal_mini_dma_run(run_path: Path, *, sample_name: str | None = None) -> Path:
    run_path.mkdir(parents=True)
    (run_path / "metadata.json").write_text(
        "{"
        f'"sample_name": "{sample_name or run_path.name}", '
        '"initial_length_mm": 58.0, '
        '"wire_diameter_mm": 0.02, '
        '"recipe": {"recipe_mode": "current_sweep_stress"}'
        "}",
        encoding="utf-8",
    )
    pd.DataFrame(
        [
            {
                "elapsed_s": 0.0,
                "recipe_mode": "current_sweep_stress",
                "automation_phase": "current",
                "automation_target_value": 50.0,
                "plateau_index": 1,
                "strain_pct": 0.1,
                "stress_mpa": 50.0,
                "load_g": 1.0,
                "resistance_ohm": 100.0,
                "current_measured_mA": 10.0,
                "current_set_mA": 10.0,
            },
            {
                "elapsed_s": 1.0,
                "recipe_mode": "current_sweep_stress",
                "automation_phase": "current",
                "automation_target_value": 50.0,
                "plateau_index": 1,
                "strain_pct": 0.4,
                "stress_mpa": 50.0,
                "load_g": 1.0,
                "resistance_ohm": 101.0,
                "current_measured_mA": 20.0,
                "current_set_mA": 20.0,
            },
        ]
    ).to_csv(run_path / "measurement.csv", index=False)
    return run_path


def test_load_run_accepts_folder_and_metadata_sample_name(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    assert run.measurement_path.name == "measurement.csv"
    assert run.sample_name == "Ni50Fe27Ga23 12_2 synthetic"
    assert run.wire_diameter_mm == pytest.approx(0.02)
    assert len(run.frame) == 45
    assert "current_mA" in run.frame.columns


def test_iter_measurement_paths_discovers_run_folders_under_parent(tmp_path: Path) -> None:
    parent = tmp_path / "mini_dma_runs"
    first_run = _write_minimal_mini_dma_run(parent / "sample_run01")
    second_run = _write_minimal_mini_dma_run(parent / "sample_run02")
    (parent / "notes.txt").write_text("not a run", encoding="utf-8")

    paths = core.iter_measurement_paths([parent, first_run, second_run / "measurement.csv"])

    assert paths == [
        (first_run / "measurement.csv").resolve(),
        (second_run / "measurement.csv").resolve(),
    ]


def test_iter_measurement_paths_skips_sidecar_and_invalid_measurements(tmp_path: Path) -> None:
    parent = tmp_path / "mini_dma_runs"
    valid_run = _write_minimal_mini_dma_run(parent / "Ni50Fe27Ga23 12_2 iso-stress_run01")
    archived_run = _write_minimal_mini_dma_run(parent / "archive" / "old_run")
    tests_run = _write_minimal_mini_dma_run(parent / "tests" / "fixture_run")
    automation_run = _write_minimal_mini_dma_run(parent / "automation_history" / "campaign_run")
    invalid_run = parent / "Ni50Fe27Ga23 12_3 notes"
    invalid_run.mkdir(parents=True)
    (invalid_run / "measurement.csv").write_text("not,a,mini,dma\n1,2,3,4\n", encoding="utf-8")

    paths = core.iter_measurement_paths([parent])

    assert paths == [(valid_run / "measurement.csv").resolve()]
    assert (archived_run / "measurement.csv").resolve() not in paths
    assert (tests_run / "measurement.csv").resolve() not in paths
    assert (automation_run / "measurement.csv").resolve() not in paths


def test_current_sweep_groups_by_target_mpa(sample_run: Path) -> None:
    run = core.load_run(sample_run / "measurement.csv")
    groups = core.current_sweep_groups(run.frame)

    targets = [target for target, _group in groups]
    assert targets == [50.0, 100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 450.0]
    assert all(len(group) >= 2 for _target, group in groups)


def test_current_sweep_groups_preserve_return_leg_duplicate_states() -> None:
    frame = pd.DataFrame(
        {
            "elapsed_s": [0.0, 1.0, 2.0, 3.0],
            "automation_phase": ["current"] * 4,
            "automation_target_value": [50.0] * 4,
            "plateau_index": [1] * 4,
            "strain_pct": [0.0, 0.5, 0.5, 0.0],
            "resistance_ohm": [100.0] * 4,
            "current_mA": [10.0, 20.0, 20.0, 10.0],
        }
    )

    groups = core.current_sweep_groups(frame)

    assert len(groups) == 1
    _target, group = groups[0]
    assert group["current_mA"].tolist() == [10.0, 20.0, 10.0]


def test_current_sweep_summary_groups_include_current_hold_rows() -> None:
    frame = pd.DataFrame(
        {
            "elapsed_s": [0.0, 1.0, 2.0, 3.0],
            "automation_phase": ["current", "current_hold", "current_hold", "current"],
            "automation_target_value": [50.0] * 4,
            "plateau_index": [1] * 4,
            "strain_pct": [0.0, 0.4, 1.2, 0.1],
            "resistance_ohm": [100.0] * 4,
            "current_mA": [30.0, 30.0, 30.0, 31.0],
            "position_mm": [0.0, 0.04, 0.12, 0.01],
        }
    )

    plot_groups = core.current_sweep_groups(frame)
    summary_groups = core.current_sweep_groups(frame, phases=core.SUMMARY_PHASES)

    assert len(plot_groups) == 1
    assert plot_groups[0][1]["automation_phase"].tolist() == ["current", "current"]
    assert len(summary_groups) == 1
    assert summary_groups[0][1]["automation_phase"].tolist() == [
        "current",
        "current_hold",
        "current_hold",
        "current",
    ]
    run = core.MiniDmaRun(
        path=Path("run"),
        measurement_path=Path("run") / "measurement.csv",
        frame=frame,
        sample_name="Ni50Fe27Ga23 12_2",
        initial_length_mm=10.0,
    )
    summary = core.summarize_current_sweep(run)

    assert summary.targets[0].max_strain_pct == pytest.approx(1.2)


def test_iso_current_run_classifies_and_groups_by_current(tmp_path: Path) -> None:
    run = core.load_run(_write_iso_current_run(tmp_path))

    assert core.is_iso_current_run(run) is True
    groups = core.iso_current_groups(run)

    assert [current for current, _group in groups] == [20.0, 40.0]
    assert groups[0][1]["_mini_dma_iso_strain_pct"].tolist() == [0.0, 0.25, 0.5, 0.75]


def test_short_iso_current_run_does_not_produce_curve(tmp_path: Path) -> None:
    run = core.load_run(_write_short_iso_current_run(tmp_path))

    assert core.is_iso_current_run(run) is True
    assert core.iso_current_groups(run) == []
    with pytest.raises(ValueError, match="No iso-current stress/strain groups"):
        core.make_iso_current_figure(run)


def test_current_sweep_with_iso_current_columns_is_not_iso_current(tmp_path: Path) -> None:
    run = core.load_run(_write_current_sweep_with_iso_current_columns(tmp_path))

    assert core.is_iso_current_run(run) is False
    assert core.supports_transition_review(run) is True
    groups = core.current_sweep_groups(run.frame)
    assert [target for target, _group in groups] == [50.0, 100.0]


def test_iso_strain_run_name_disables_transition_review(tmp_path: Path) -> None:
    run = core.load_run(_write_iso_strain_named_current_sweep(tmp_path))

    assert core.is_iso_current_run(run) is False
    assert core.supports_transition_review(run) is False


def test_iso_current_figure_uses_strain_stress_axes_and_current_legend(tmp_path: Path) -> None:
    run = core.load_run(_write_iso_current_run(tmp_path))

    fig = core.make_iso_current_figure(run)
    try:
        ax = fig.axes[0]
        assert ax.get_xlabel() == "Strain [%] (l\u2080 = 58 mm)"
        assert ax.get_ylabel() == "Stress [MPa] (d = 20 \u00b5m)"
        assert ax.lines[0].get_xdata().tolist() == [0.0, 0.25, 0.5, 0.75]
        assert ax.lines[0].get_ydata().tolist() == pytest.approx([35.0, 45.5, 56.0, 66.5])
        assert ax.lines[0].get_label() == "20 mA / 64 A/mm\u00b2"
        assert ax.get_legend().get_title().get_text() == "Current / current density"
        assert len(fig.axes) == 3
        top_ax = fig.axes[1]
        right_ax = fig.axes[2]
        assert top_ax.get_xlabel() == "Displacement [mm]"
        assert top_ax.get_ylabel() == ""
        assert right_ax.get_xlabel() == ""
        assert right_ax.get_ylabel() == "Load [g]"
    finally:
        plt.close(fig)


def test_make_figures_create_one_line_per_target(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    strain_fig = core.make_strain_current_figure(run)
    resistance_fig = core.make_resistance_current_figure(run)
    try:
        strain_ax = strain_fig.axes[0]
        resistance_ax = resistance_fig.axes[0]
        assert len(strain_ax.lines) == 9
        assert len(resistance_ax.lines) == 9
        assert all(line.get_marker() == "o" for line in strain_ax.lines)
        assert all(line.get_marker() == "o" for line in resistance_ax.lines)
        assert strain_ax.get_xlabel() == "Current [mA] (80 mA = 255 A/mm², d = 20 µm)"
        assert strain_ax.get_ylabel() == "Strain [%] (l₀ = 60 mm)"
        assert resistance_ax.get_ylabel() == "Resistance [Ohm]"
        group = core.current_sweep_groups(run.frame)[0][1]
        target_range = core._strain_from_trace_minimum_length(run, group).max()
        assert strain_ax.lines[0].get_label() == f"50 MPa / 1.6 g / {core._format_compact_number(target_range)}%"
        assert strain_ax.get_legend().get_title().get_text() == "Stress / load / strain range"
    finally:
        plt.close(strain_fig)
        plt.close(resistance_fig)


def test_mini_dma_axis_labels_survive_origin_export_label_splitting() -> None:
    x_label = "Current [mA] (80 mA = 279 A/mm², d = 19.1 µm)"
    y_label = "Strain [%] (l₀ = 50 mm)"

    assert PyPlotWindow._label_parts(x_label) == (x_label, "")
    assert PyPlotWindow._label_parts(y_label) == (y_label, "")
    assert PyPlotWindow._label_parts("Resistance [Ohm]") == ("Resistance", "Ohm")


def test_origin_line_symbol_style_uses_mini_dma_markers() -> None:
    class _FakePlot:
        def __init__(self) -> None:
            self.commands: list[str] = []
            self.symbol_kind = 0
            self.symbol_size = 0.0

        def set_cmd(self, command: str, *_args: object) -> None:
            self.commands.append(command)

    plot = _FakePlot()

    assert PyPlotWindow._origin_marker_active("o", 3.5) is True
    PyPlotWindow._apply_origin_plot_style(
        plot,
        color="#1f77b4",
        show_symbols=True,
        symbol_size=6.0,
    )

    assert "-k 2" in plot.commands
    assert "-kf 0" in plot.commands
    assert "-z 6" in plot.commands
    assert plot.symbol_kind == 2
    assert plot.symbol_size == pytest.approx(6.0)


def test_resistance_current_figure_can_show_power_top_axis(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    fig = core.make_resistance_current_figure(run, show_power_top_axis=True)
    try:
        assert len(fig.axes) == 2
        top_ax = fig.axes[1]
        assert top_ax.get_xlabel() == "Power/cm [mW/cm]"
        assert top_ax.get_xlim() == pytest.approx(fig.axes[0].get_xlim())
        assert any(label.get_text() for label in top_ax.get_xticklabels())
    finally:
        plt.close(fig)


def test_strain_current_figure_can_show_power_top_axis(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    fig = core.make_strain_current_figure(run, show_power_top_axis=True)
    try:
        assert len(fig.axes) == 2
        top_ax = fig.axes[1]
        assert top_ax.get_xlabel() == "Power/cm [mW/cm]"
        assert top_ax.get_xlim() == pytest.approx(fig.axes[0].get_xlim())
        assert any(label.get_text() for label in top_ax.get_xticklabels())
    finally:
        plt.close(fig)


def test_strain_current_figure_can_show_absolute_power_top_axis(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    fig = core.make_strain_current_figure(
        run,
        show_power_top_axis=True,
        power_axis_mode=core.POWER_AXIS_ABSOLUTE_MW,
    )
    try:
        assert len(fig.axes) == 2
        assert fig.axes[1].get_xlabel() == "Power [mW]"
    finally:
        plt.close(fig)


def test_strain_current_figure_marks_first_overheating_target(tmp_path: Path) -> None:
    run_path = tmp_path / "run"
    run_path.mkdir()
    measurement_path = run_path / "measurement.csv"
    metadata_path = run_path / "metadata.json"
    metadata_path.write_text(
        '{"controlled_current_sweep": {"first_overheating": true, '
        '"first_overheating_target_mpa": 20.0}}',
        encoding="utf-8",
    )
    frame = pd.DataFrame(
        {
            "elapsed_s": [0.0, 1.0, 2.0, 3.0],
            "automation_phase": ["current"] * 4,
            "automation_target_value": [20.0, 20.0, 50.0, 50.0],
            "plateau_index": [None, None, 1, 1],
            "strain_pct": [0.0, 0.2, 0.1, 0.3],
            "resistance_ohm": [100.0, 101.0, 102.0, 103.0],
            "current_measured_mA": [10.0, 20.0, 10.0, 20.0],
            "current_set_mA": [10.0, 20.0, 10.0, 20.0],
        }
    )
    frame.to_csv(measurement_path, index=False)
    run = core.load_run(run_path)

    fig = core.make_strain_current_figure(run)
    try:
        lines = fig.axes[0].lines
        assert [line.get_label() for line in lines] == [
            "1st: 20MPa / 0.2%",
            "50 MPa / 0.2%",
        ]
        assert lines[0].get_linestyle() == "--"
        assert lines[0].get_marker() == "D"
        assert lines[1].get_linestyle() == "-"
        assert lines[1].get_marker() == "o"
    finally:
        plt.close(fig)


def test_first_overheating_does_not_replace_normal_same_target(tmp_path: Path) -> None:
    run_path = tmp_path / "run"
    run_path.mkdir()
    measurement_path = run_path / "measurement.csv"
    (run_path / "metadata.json").write_text(
        '{"controlled_current_sweep": {"first_overheating": true, '
        '"first_overheating_target_mpa": 50.0}}',
        encoding="utf-8",
    )
    frame = pd.DataFrame(
        {
            "elapsed_s": [0.0, 1.0, 2.0, 3.0],
            "automation_phase": ["current"] * 4,
            "automation_target_value": [50.0, 50.0, 50.0, 50.0],
            "plateau_index": [None, None, 1, 1],
            "strain_pct": [0.0, 0.2, 0.1, 0.3],
            "resistance_ohm": [100.0, 101.0, 102.0, 103.0],
            "current_measured_mA": [10.0, 20.0, 10.0, 20.0],
            "current_set_mA": [10.0, 20.0, 10.0, 20.0],
        }
    )
    frame.to_csv(measurement_path, index=False)
    run = core.load_run(run_path)

    groups = core.current_sweep_groups(run.frame)
    assert [target for target, _group in groups] == [50.0, 50.0]

    fig = core.make_strain_current_figure(run)
    try:
        lines = fig.axes[0].lines
        assert [line.get_label() for line in lines] == [
            "1st: 50MPa / 0.2%",
            "50 MPa / 0.2%",
        ]
        assert lines[0].get_linestyle() == "--"
        assert lines[1].get_linestyle() == "-"
    finally:
        plt.close(fig)


def test_first_overheating_target_mpa_reads_recipe_metadata(tmp_path: Path) -> None:
    run = core.MiniDmaRun(
        path=tmp_path,
        measurement_path=tmp_path / "measurement.csv",
        frame=pd.DataFrame(),
        sample_name="sample",
    )
    (tmp_path / "metadata.json").write_text(
        '{"recipe": {"current_sweep": {"first_overheating": "true", '
        '"first_overheating_target_mpa": 25.0}}}',
        encoding="utf-8",
    )

    assert core.first_overheating_target_mpa(run) == pytest.approx(25.0)


def test_power_axis_label_and_scale_uses_initial_length_for_mw_per_cm() -> None:
    run = core.MiniDmaRun(
        path=Path("run"),
        measurement_path=Path("run") / "measurement.csv",
        frame=pd.DataFrame(),
        sample_name="sample",
        initial_length_mm=25.0,
    )

    assert core.power_axis_label_and_scale(run) == ("Power/cm [mW/cm]", pytest.approx(0.4))


def test_strain_current_figure_can_use_each_trace_minimum_as_l0(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    fig = core.make_strain_current_figure(run, zero_minimum_strain=True)
    try:
        ax = fig.axes[0]
        assert ax.get_ylabel() == "Strain [%] (per-curve l₀)"
        assert len(ax.lines) == 9
        groups = core.current_sweep_groups(run.frame)
        for line, (_target, group) in zip(ax.lines, groups, strict=True):
            y_values = line.get_ydata()
            assert min(y_values) == pytest.approx(0.0)
            assert max(y_values) >= 0.0

        first_target, first_group = groups[0]
        assert first_target == pytest.approx(50.0)
        shifted = first_group["strain_pct"] - first_group["strain_pct"].min()
        recalculated = core.strain_from_trace_minimum_length(run, first_group)
        assert recalculated.max() != pytest.approx(shifted.max())
    finally:
        plt.close(fig)


def test_strain_current_figure_can_use_global_minimum_as_shared_l0(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    fig = core.make_strain_current_figure(
        run,
        strain_baseline_mode=core.STRAIN_BASELINE_GLOBAL_MINIMUM,
    )
    try:
        ax = fig.axes[0]
        assert ax.get_ylabel() == "Strain [%] (l₀ = 50 mm)"
        minima = [min(line.get_ydata()) for line in ax.lines]
        assert min(minima) == pytest.approx(0.0)
        assert any(value > 0.0 for value in minima)
    finally:
        plt.close(fig)


@pytest.mark.parametrize("gauge", [None, 100.0])
def test_shared_plot_and_target_legends_use_distinct_minima(gauge, tmp_path):
    # For an original 100 mm gauge, the two curves span 80–88 and 110–121 mm.
    frame = pd.DataFrame({
        "automation_target_value": [50., 50., 100., 100.],
        "elapsed_s": range(4), "automation_phase": ["current"] * 4,
        "current_mA": [1., 2., 1., 2.], "resistance_ohm": [10.] * 4,
        "strain_pct": [-20., -12., 10., 21.],
    })
    run = core.MiniDmaRun(path=tmp_path, measurement_path=tmp_path / "measurement.csv",
                          frame=frame, sample_name="synthetic", initial_length_mm=gauge)
    for mode, expected in [(core.STRAIN_BASELINE_GLOBAL_MINIMUM, [[0, 10], [37.5, 51.25]]),
                           (core.STRAIN_BASELINE_PER_TARGET_MINIMUM, [[0, 10], [0, 10]])]:
        fig = core.make_strain_current_figure(run, strain_baseline_mode=mode)
        try:
            for line, values in zip(fig.axes[0].lines, expected, strict=True):
                np.testing.assert_allclose(line.get_ydata(), values, atol=1e-10)
                assert line.get_label().endswith(" / 10%")
        finally:
            plt.close(fig)


def test_transition_strain_interpolation_uses_heating_and_cooling_legs() -> None:
    current = pd.Series([0.0, 10.0, 20.0, 10.0, 0.0])
    strain = pd.Series([0.0, 1.0, 2.0, 3.0, 4.0])

    values = core.interpolate_transition_strain_pct(
        current,
        strain,
        {"As": 5.0, "Af": 15.0, "Ms": 15.0, "Mf": 5.0},
    )

    assert values == pytest.approx(
        {"As": 0.5, "Af": 1.5, "Ms": 2.5, "Mf": 3.5}
    )


def test_transition_strain_interpolation_does_not_extrapolate() -> None:
    values = core.interpolate_transition_strain_pct(
        pd.Series([0.0, 10.0, 20.0, 10.0]),
        pd.Series([0.0, 1.0, 2.0, 3.0]),
        {"As": 25.0, "Mf": -1.0},
    )

    assert values == {}


def test_build_plot_frame_pairs_current_with_requested_y_column(sample_run: Path) -> None:
    run = core.load_run(sample_run)
    frame = core.build_plot_frame(run, y_column="strain_pct")

    assert "50_MPa_current_mA" in frame.columns
    assert "50_MPa_strain_pct" in frame.columns
    assert "450_MPa_current_mA" in frame.columns
    assert "450_MPa_strain_pct" in frame.columns


def test_power_axis_points_use_current_and_resistance(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    currents, resistances = core.power_axis_points(run)

    assert len(currents) == len(resistances)
    assert len(currents) == 45
    assert min(currents) >= 0.0
    assert min(resistances) > 0.0


def test_summarize_current_sweep_reports_per_target_strain_with_per_curve_l0(sample_run: Path) -> None:
    run = core.load_run(sample_run)

    summary = core.summarize_current_sweep(run)

    assert len(summary.targets) == 9
    first = summary.targets[0]
    assert first.stress_mpa == pytest.approx(50.0)
    assert first.load_g == pytest.approx(1.6018, abs=0.001)
    assert first.l0_mm == pytest.approx(50.0)
    assert first.max_current_mA == pytest.approx(80.0)
    assert first.max_strain_pct == pytest.approx(6.0)
    assert first.strain_at_max_current_pct == pytest.approx(4.0)
    assert first.current_at_max_strain_mA == pytest.approx(20.0)
    lines = core.format_current_sweep_strain_summary(summary)
    assert lines[0].startswith("50 MPa / 1.6 g:")
    assert "6% @ 20 mA" in lines[0]
    assert core.format_current_sweep_break_summary(summary) == ""


def test_strain_summary_reports_peak_strain_not_strain_at_max_current() -> None:
    summary = core.CurrentSweepSummary(
        targets=(
            core.CurrentSweepTargetSummary(
                stress_mpa=50.0,
                load_g=1.56,
                l0_mm=60.0,
                max_current_mA=80.0,
                max_strain_pct=2.5,
                strain_at_max_current_pct=1.25,
                current_at_max_strain_mA=42.0,
            ),
        ),
    )

    assert core.format_current_sweep_strain_summary(summary) == [
        "50 MPa / 1.56 g: 2.5% @ 42 mA"
    ]


def test_summarize_current_sweep_estimates_transition_currents_from_up_down_legs() -> None:
    heating_current = np.linspace(1.0, 100.0, 120)
    cooling_current = np.linspace(100.0, 1.0, 120)

    def piecewise(current: np.ndarray, start: float, finish: float) -> np.ndarray:
        before = 12.0 - current * 0.002
        start_value = 12.0 - start * 0.002
        transition = start_value - (current - start) * 0.04
        finish_value = start_value - (finish - start) * 0.04
        after = finish_value - (current - finish) * 0.003
        return np.where(current < start, before, np.where(current <= finish, transition, after))

    frame = pd.DataFrame(
        {
            "elapsed_s": np.arange(240, dtype=float),
            "automation_phase": ["current"] * 240,
            "automation_target_value": [50.0] * 240,
            "plateau_index": [1] * 240,
            "strain_pct": np.concatenate(
                [
                    piecewise(heating_current, 30.0, 70.0),
                    piecewise(cooling_current, 25.0, 65.0),
                ]
            ),
            "resistance_ohm": [100.0] * 240,
            "current_mA": np.concatenate([heating_current, cooling_current]),
            "current_set_mA": np.concatenate([heating_current, cooling_current]),
            "current_measured_mA": np.concatenate([heating_current, cooling_current]),
        }
    )
    run = core.MiniDmaRun(
        path=Path("run"),
        measurement_path=Path("run") / "measurement.csv",
        frame=frame,
        sample_name="Ni50Fe27Ga23 12_2",
    )

    summary = core.summarize_current_sweep(run)

    target = summary.targets[0]
    assert target.as_current_mA == pytest.approx(30.0, abs=1.5)
    assert target.af_current_mA == pytest.approx(70.0, abs=1.5)
    assert target.ms_current_mA == pytest.approx(65.0, abs=1.5)
    assert target.mf_current_mA == pytest.approx(25.0, abs=1.5)
    lines = core.format_current_sweep_transition_summary(summary)
    assert lines == ["50 MPa: As 30 mA, Af 70 mA, Ms 65 mA, Mf 25 mA"]


@pytest.mark.serial
def test_summarize_current_sweep_large_multi_target_trace_stays_fast() -> None:
    rows: list[dict[str, float | str | int]] = []

    def piecewise(current: np.ndarray, start: float, finish: float, offset: float) -> np.ndarray:
        before = offset + 12.0 - current * 0.002
        start_value = offset + 12.0 - start * 0.002
        transition = start_value - (current - start) * 0.04
        finish_value = start_value - (finish - start) * 0.04
        after = finish_value - (current - finish) * 0.003
        return np.where(current < start, before, np.where(current <= finish, transition, after))

    for target_index, target in enumerate((50.0, 100.0, 150.0, 200.0, 250.0, 300.0)):
        heating_current = np.linspace(1.0, 120.0, 600)
        cooling_current = np.linspace(120.0, 1.0, 600)
        strain = np.concatenate(
            [
                piecewise(heating_current, 35.0, 80.0, target_index * 0.25),
                piecewise(cooling_current, 30.0, 75.0, target_index * 0.25),
            ]
        )
        current = np.concatenate([heating_current, cooling_current])
        for index, (current_mA, strain_pct) in enumerate(zip(current, strain, strict=True)):
            rows.append(
                {
                    "elapsed_s": float(len(rows)),
                    "automation_phase": "current",
                    "automation_target_value": target,
                    "plateau_index": target_index,
                    "strain_pct": float(strain_pct),
                    "resistance_ohm": 100.0,
                    "current_mA": float(current_mA),
                    "current_set_mA": float(current_mA),
                    "current_measured_mA": float(current_mA),
                }
            )
    frame = pd.DataFrame(rows)
    run = core.MiniDmaRun(
        path=Path("large-run"),
        measurement_path=Path("large-run") / "measurement.csv",
        frame=frame,
        sample_name="Ni50Fe27Ga23 12_2",
    )

    started = time.perf_counter()
    summary = core.summarize_current_sweep(run)
    elapsed_s = time.perf_counter() - started

    assert len(summary.targets) == 6
    assert summary.targets[0].as_current_mA == pytest.approx(35.0, abs=2.0)
    assert summary.targets[0].af_current_mA == pytest.approx(80.0, abs=2.0)
    assert elapsed_s < 5.0


def test_summarize_current_sweep_prefers_horizontal_heating_after_fit() -> None:
    heating_current = np.linspace(1.0, 100.0, 160)
    cooling_current = np.linspace(100.0, 1.0, 160)

    def heating_piecewise(current: np.ndarray) -> np.ndarray:
        start = 30.0
        finish = 94.0
        before = 12.0 - current * 0.002
        start_value = 12.0 - start * 0.002
        transition = start_value - (current - start) * 0.045
        finish_value = start_value - (finish - start) * 0.045
        after = finish_value - (current - finish) * 0.001
        return np.where(current < start, before, np.where(current <= finish, transition, after))

    def cooling_piecewise(current: np.ndarray) -> np.ndarray:
        start = 30.0
        finish = 70.0
        before = 8.0 - current * 0.001
        start_value = 8.0 - start * 0.001
        transition = start_value - (current - start) * 0.04
        finish_value = start_value - (finish - start) * 0.04
        after = finish_value - (current - finish) * 0.001
        return np.where(current < start, before, np.where(current <= finish, transition, after))

    frame = pd.DataFrame(
        {
            "elapsed_s": np.arange(320, dtype=float),
            "automation_phase": ["current"] * 320,
            "automation_target_value": [50.0] * 320,
            "plateau_index": [1] * 320,
            "strain_pct": np.concatenate(
                [
                    heating_piecewise(heating_current),
                    cooling_piecewise(cooling_current),
                ]
            ),
            "resistance_ohm": [100.0] * 320,
            "current_mA": np.concatenate([heating_current, cooling_current]),
            "current_set_mA": np.concatenate([heating_current, cooling_current]),
            "current_measured_mA": np.concatenate([heating_current, cooling_current]),
        }
    )
    run = core.MiniDmaRun(
        path=Path("run"),
        measurement_path=Path("run") / "measurement.csv",
        frame=frame,
        sample_name="Ni50Fe27Ga23 12_2",
    )

    summary = core.summarize_current_sweep(run)
    heating, cooling = core._split_current_sweep_legs(frame)
    fit = core._fit_current_transition(
        heating,
        frame["strain_pct"],
        after_slope_hint=core._high_current_cooling_slope(cooling, frame["strain_pct"]),
        prefer_horizontal_after=True,
    )

    target = summary.targets[0]
    assert target.af_current_mA == pytest.approx(94.0, abs=1.5)
    assert fit is not None
    assert fit.finish_x == pytest.approx(94.0, abs=1.5)
    assert abs(fit.after.slope) < 0.005
    assert fit.transition.slope < 0.0


def test_summarize_current_sweep_rejects_wrong_signed_strain_transition() -> None:
    heating_current = np.linspace(1.0, 100.0, 120)
    cooling_current = np.linspace(100.0, 1.0, 120)

    def wrong_signed_piecewise(
        current: np.ndarray,
        start: float,
        finish: float,
    ) -> np.ndarray:
        before = 0.1 + current * 0.002
        start_value = 0.1 + start * 0.002
        transition = start_value + (current - start) * 0.04
        finish_value = start_value + (finish - start) * 0.04
        after = finish_value + (current - finish) * 0.003
        return np.where(
            current < start,
            before,
            np.where(current <= finish, transition, after),
        )

    frame = pd.DataFrame(
        {
            "elapsed_s": np.arange(240, dtype=float),
            "automation_phase": ["current"] * 240,
            "automation_target_value": [50.0] * 240,
            "plateau_index": [1] * 240,
            "strain_pct": np.concatenate(
                [
                    wrong_signed_piecewise(heating_current, 30.0, 70.0),
                    wrong_signed_piecewise(cooling_current, 25.0, 65.0),
                ]
            ),
            "resistance_ohm": [100.0] * 240,
            "current_mA": np.concatenate([heating_current, cooling_current]),
            "current_set_mA": np.concatenate([heating_current, cooling_current]),
            "current_measured_mA": np.concatenate([heating_current, cooling_current]),
        }
    )
    run = core.MiniDmaRun(
        path=Path("run"),
        measurement_path=Path("run") / "measurement.csv",
        frame=frame,
        sample_name="Ni50Fe27Ga23 12_2",
    )

    summary = core.summarize_current_sweep(run)

    target = summary.targets[0]
    assert target.as_current_mA is None
    assert target.af_current_mA is None
    assert target.ms_current_mA is None
    assert target.mf_current_mA is None
    assert core.format_current_sweep_transition_summary(summary) == []


def test_summarize_current_sweep_detects_voltage_limit_break() -> None:
    frame = pd.DataFrame(
        {
            "elapsed_s": [0.0, 1.0, 2.0],
            "automation_phase": ["current", "current", "current"],
            "automation_target_value": [400.0, 400.0, 400.0],
            "plateau_index": [1, 1, 1],
            "strain_pct": [0.0, 0.5, 0.7],
            "resistance_ohm": [100.0, 110.0, 0.0],
            "current_mA": [5.0, 20.0, 0.2],
            "current_set_mA": [5.0, 20.0, 35.0],
            "current_measured_mA": [5.0, 20.0, 0.2],
            "voltage_V": [0.5, 2.0, 9.9],
            "position_mm": [0.0, 0.05, 0.07],
        }
    )
    run = core.MiniDmaRun(
        path=Path("run"),
        measurement_path=Path("run") / "measurement.csv",
        frame=frame,
        sample_name="Ni50Fe27Ga23 12_3",
        initial_length_mm=10.0,
        wire_diameter_mm=0.0191,
    )

    summary = core.summarize_current_sweep(run, voltage_limit_v=10.0)

    assert summary.break_point is not None
    assert summary.break_point.stress_mpa == pytest.approx(400.0)
    assert summary.break_point.load_g == pytest.approx(11.69, abs=0.01)
    assert summary.break_point.current_mA == pytest.approx(35.0)
    assert "400 MPa / 11.69 g @ 35 mA" in core.format_current_sweep_break_summary(summary)


def test_plugin_is_registered() -> None:
    registry = builtin_plugin_registry()

    assert "TMA" in registry
    assert registry["TMA"] is TmaPlugin
    assert MiniDmaPlugin is TmaPlugin


def test_plugin_defaults_to_global_strain_baseline_and_power_axis() -> None:
    app = _ensure_qapp()
    host = QtWidgets.QWidget()
    plugin = TmaPlugin(host, "TMA")
    try:
        plugin.settings_widget()
        assert plugin._strain_baseline_mode() == core.STRAIN_BASELINE_GLOBAL_MINIMUM
        assert plugin._show_power_top_axis_enabled() is True
        assert plugin._power_axis_mode() == core.POWER_AXIS_NORMALIZED_MW_PER_CM
        plugin._set_power_axis_mode(core.POWER_AXIS_ABSOLUTE_MW)
        assert plugin._power_axis_mode() == core.POWER_AXIS_ABSOLUTE_MW
        plugin._set_strain_baseline_mode(core.STRAIN_BASELINE_PER_TARGET_MINIMUM)
        assert plugin._strain_baseline_mode() == core.STRAIN_BASELINE_PER_TARGET_MINIMUM
    finally:
        host.close()
        app.processEvents()


def test_tma_transition_signal_gate_rejects_trace_noise() -> None:
    before = core.LinearSegmentFit(0.001, 0.0, 0.0, 20.0, 0.01)
    transition = core.LinearSegmentFit(-0.01, 0.0, 20.0, 30.0, 0.01)
    after = core.LinearSegmentFit(0.001, 0.0, 30.0, 50.0, 0.01)
    fit = core.TangentTransitionFit(
        start_x=20.0,
        finish_x=30.0,
        before=before,
        transition=transition,
        after=after,
        rmse=0.01,
    )

    assert not core._mini_dma_transition_signal_is_large_enough(
        fit,
        pd.Series([0.0, 0.3]),
    )
    assert not core._mini_dma_transition_signal_is_large_enough(
        fit,
        pd.Series([0.0, 0.6]),
    )

    strong_fit = core.TangentTransitionFit(
        start_x=20.0,
        finish_x=30.0,
        before=before,
        transition=core.LinearSegmentFit(-0.02, 0.0, 20.0, 30.0, 0.01),
        after=after,
        rmse=0.01,
    )
    assert core._mini_dma_transition_signal_is_large_enough(
        strong_fit,
        pd.Series([0.0, 0.6]),
    )


@pytest.mark.parametrize("figure_factory", [core.make_strain_current_figure, core.make_resistance_current_figure])
def test_voltage_limit_unwind_survives_loading_grouping_and_rendering(tmp_path, figure_factory):
    run_path = tmp_path / "sample iso-stress"
    run_path.mkdir()
    currents = [1., 10., 20., 30., 20., 10., 1., 1.]
    pd.DataFrame({
        "elapsed_s": range(8),
        "automation_phase": ["current"] * 4 + ["current_limit_unwind"] * 3 + ["target_ramp"],
        "automation_target_value": [50.] * 8,
        "plateau_index": [1] * 8,
        "strain_pct": [0., .2, .4, .6, .5, .3, .1, 9.],
        "resistance_ohm": [100.] * 8,
        "current_measured_mA": currents,
    }).to_csv(run_path / "measurement.csv", index=False)
    run = core.load_run(run_path)
    for phases in (None, core.SUMMARY_PHASES):
        groups = core.current_sweep_groups(run.frame, phases=phases)
        assert len(groups) == 1
        assert groups[0][1].current_mA.tolist() == currents[:7]
        heating, cooling = core._split_current_sweep_legs(groups[0][1])
        assert heating.current_mA.tolist() == currents[:4]
        assert cooling.current_mA.tolist() == currents[3:7]
    figure = figure_factory(run)
    assert figure.axes[0].lines[0].get_xdata().tolist() == currents[:7]


@pytest.mark.parametrize("plot_kind", ["strain_current", "resistance_current"])
def test_repeated_target_sweeps_survive_shared_origin_workbook(tmp_path, monkeypatch, plot_kind):
    monkeypatch.setenv("PYTEST_QSETTINGS_ROOT", str(tmp_path / "settings"))
    app = _ensure_qapp()
    host = PyPlotWindow(title="Repeated sweep export test")
    plugin = TmaPlugin(host, "TMA")
    plugin.settings_widget()
    plugin._show_power_top_axis_checkbox.setChecked(False)
    run = core.MiniDmaRun(
        path=tmp_path, measurement_path=tmp_path / "measurement.csv",
        frame=pd.DataFrame(), sample_name="Repeated target",
    )
    figure = plt.Figure()
    axes = figure.add_subplot(111)
    axes.plot([1., 20., 1.], [0., 1., .2], label="375 MPa / 3 g")
    axes.plot([1., 30., 1.], [.3, 2., .5], label="375 MPa / 3 g")
    try:
        plugin._create_plot_tab(run, figure, plot_kind=plot_kind)
        workbooks = host._shared_plot_workbooks_for_plugin("TMA")
        assert len(workbooks) == 1
        sheet = host._worksheets[workbooks[0].worksheets[0]]
        pairs = host._origin_plot_pairs(sheet.dataframe, sheet.axis_roles)
        assert len(pairs) == 2
        for (x_index, y_index), line in zip(pairs, axes.lines):
            np.testing.assert_array_equal(sheet.dataframe.iloc[:, x_index].dropna(), line.get_xdata())
            np.testing.assert_array_equal(sheet.dataframe.iloc[:, y_index].dropna(), line.get_ydata())
    finally:
        host.close()
        app.processEvents()
