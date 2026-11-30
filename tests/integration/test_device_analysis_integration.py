from pathlib import Path

from click.testing import CliRunner

from device_analysis.scripts.device_analysis_script import device_analysis_cli

DATA = Path(__file__).parent.parent / "data" / "counts.csv"


def test_command_prints_the_mean_per_device():
    result = CliRunner().invoke(device_analysis_cli, ["--input", str(DATA)])
    assert result.exit_code == 0
    assert "DEV-A" in result.output
    assert "175.00" in result.output
    assert "210.00" in result.output
