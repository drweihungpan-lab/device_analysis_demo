"""CLI script for the device_analysis package, called on the command line"""

import click

from device_analysis.device_analysis import format_csv, read_counts, summarize_devices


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
    """Print device, mean, median and non-zero days as CSV. Referenced in setup.cfg"""
    click.echo(format_csv(summarize_devices(read_counts(input_path))), nl=False)
