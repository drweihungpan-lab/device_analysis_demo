# device_analysis package

The Reference Backend repo for the 3R course: the command prints the mean `daily_count` per device from a CSV with `device_id` and `daily_count` columns. Data must be synthetic.

## Usage

```bash
pip install -r requirements.txt
pip install .
device_analysis --input ../3R-device-example/data/device_counts.csv
```

## Tests

```bash
make install-dev
make test-all
```

`tests/unit` tests `mean_daily_count` on tiny hand-made CSVs; `tests/integration` runs the command on `tests/data/counts.csv`.

## Release

Version `0.1.0`: git tag `v0.1.0` and Docker Hub image `<dockerhub-user>/device_analysis:0.1.0`, built for `linux/amd64`.

From the folder that contains `3R-device-example`:

```bash
cd 3R-device-example
docker run --rm -v "$PWD/data:/data" <dockerhub-user>/device_analysis:0.1.0 --input /data/device_counts.csv
```

Expected output:

```text
DEV-A  174.00
DEV-B  209.94
DEV-C  254.77
```
