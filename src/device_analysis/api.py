"""HTTP API for the device_analysis package."""

from fastapi import FastAPI, File, HTTPException, UploadFile

from device_analysis.device_analysis import mean_daily_count

app = FastAPI(title="device_analysis API")


@app.get("/health")
def health():
    """Report that the API is up."""
    return {"status": "ok"}


@app.post("/predict")
def predict(file: UploadFile = File(...)):
    """Return the mean daily_count per device of the uploaded CSV."""
    try:
        means = mean_daily_count(file.file)
    except ValueError as error:
        raise HTTPException(
            status_code=422, detail=f"{file.filename}: {error}"
        ) from error
    return {
        "devices": [
            {"device_id": device, "mean_daily_count": mean}
            for device, mean in sorted(means.items())
        ]
    }
