"""CLI script for the device_analysis package, called on the command line"""

import click

from device_analysis.device_analysis import mean_daily_count


@click.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False),
    help="CSV file with device_id and daily_count columns",
)
@click.version_option()
def device_analysis_cli(input_path):
    """Print the mean daily_count per device. Referenced in setup.cfg"""
    for device, mean in mean_daily_count(input_path).items():
        click.echo(f"{device}  {mean:.2f}")
