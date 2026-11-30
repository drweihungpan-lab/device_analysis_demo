from pathlib import Path

from click.testing import CliRunner

from device_analysis.scripts.device_analysis_script import device_analysis_cli

DATA = Path(__file__).parent.parent / "data" / "counts.csv"


def test_command_prints_device_mean_median_nonzero_days_as_csv():
    result = CliRunner().invoke(device_analysis_cli, ["--input", str(DATA)])
    assert result.exit_code == 0
    assert result.output == (
        "device,mean,median,nonzero_days\n"
        "DEV-A,175.00,175.00,2\n"
        "DEV-B,210.00,210.00,2\n"
    )
