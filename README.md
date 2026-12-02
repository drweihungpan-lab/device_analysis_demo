# device_analysis package

The Reference Backend repo for the 3R course: the command and the API return the mean `daily_count` per device from a CSV with `device_id` and `daily_count` columns. Data must be synthetic.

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

Version `0.2.0`: git tag `v0.2.0` and Docker Hub image `<dockerhub-user>/device_analysis:0.2.0`, built for `linux/amd64`. The same image runs the command (its `ENTRYPOINT`) or the API (Compose overrides the entrypoint).

From the folder that contains `3R-device-example`:

```bash
cd 3R-device-example
docker run --rm -v "$PWD/data:/data" <dockerhub-user>/device_analysis:0.2.0 --input /data/device_counts.csv
```

Expected output:

```text
device,mean,median,nonzero_days
DEV-A,174.00,179.00,352
DEV-B,209.94,217.00,351
DEV-C,254.77,260.00,357
```

## Run the app

```bash
docker compose up --build
```

Open <http://localhost:8501>, upload `3R-device-example/data/device_counts.csv`, and select **Send to backend**. The table shows the three means above.

A controlled fault: with `BACKEND_URL: http://backend:8001` the page says it could not connect to `http://backend:8001`, and `docker compose logs backend` shows no request at all.

## Run the API alone

```bash
uvicorn device_analysis.api:app --port 8000
```

Open <http://127.0.0.1:8000/docs> (Swagger UI). For each check, open the row, select **Try it out**, then **Execute**:

1. `GET /health` → `200`, `{"status": "ok"}`.
2. `POST /predict` with `3R-device-example/data/device_counts.csv` → `200`, DEV-A 174.00, DEV-B 209.94, DEV-C 254.77.
3. `POST /predict` with `3R-device-example/data/device_counts_bad.csv` → `422`, `device_counts_bad.csv: no daily_count column in the CSV`.

`Ctrl+C` stops the server. Stop it before `docker compose up`: both use port 8000.

## Local versus Docker

Criterion: device names equal; means equal to two decimals.

| Run | DEV-A | DEV-B | DEV-C |
| --- | --- | --- | --- |
| `device_analysis --input …` | 174.00 | 209.94 | 254.77 |
| `docker run … 0.2.0 --input …` | 174.00 | 209.94 | 254.77 |
| API in Docker (`/predict`, rounded) | 174.00 | 209.94 | 254.77 |

All three agree.

## Example data

`data/device_counts.csv` is a copy of the `3R-device-example` data. `data/device_counts_example2.csv` is a smaller synthetic dataset (seed `20260101`): three devices (`DEV-X`, `DEV-Y`, `DEV-Z`) over 30 days (2026-01-01 to 2026-01-30), with about 15% zero-count days.

The library also provides `read_counts`, `summarize_devices`, `format_summaries` and `format_table` in `device_analysis.device_analysis`. They give per-device non-zero days, median and mean cycle. The command does not use them yet.
