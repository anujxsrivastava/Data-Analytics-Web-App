import io
from pathlib import Path

import pandas as pd
from data_analyzer.app import app, get_duplicates, get_shape, get_outliers


def test_data_analysis_reports_duplicates_and_outliers():
    df = pd.DataFrame({"score": [1, 1, 2, 2, 100]})
    assert get_shape(df) == "Dataset Shape: 5 rows × 1 columns"
    assert get_duplicates(df) == "Number of duplicate rows: 2"
    assert get_outliers(df).split() == ["score", "1"]


def test_csv_upload_analysis_and_chart(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "UPLOAD_FOLDER", str(tmp_path / "uploads"))
    monkeypatch.setitem(app.config, "STATIC_FOLDER", str(tmp_path / "static"))
    client = app.test_client()
    response = client.post("/upload", data={"file": (io.BytesIO(b"score,label\n1,a\n2,b\n2,b\n"), "sample.csv")})
    assert response.status_code == 200
    assert (tmp_path / "uploads/sample.csv").is_file()
    response = client.post("/analyze/sample.csv", data={"action": "duplicates"})
    assert b"Number of duplicate rows: 1" in response.data
    response = client.post("/visualize/sample.csv", data={"viz": "histogram", "column": "score"})
    assert response.status_code == 200
    assert (tmp_path / "static/images/sample.csv_histogram_score.png").read_bytes().startswith(b"\x89PNG")
