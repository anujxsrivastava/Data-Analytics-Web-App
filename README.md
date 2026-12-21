# CSV Analysis Dashboard

[![CI](https://github.com/anujxsrivastava/Data-Analytics-Web-App/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anujxsrivastava/Data-Analytics-Web-App/actions/workflows/ci.yml)

Upload a CSV, explore columns and visualise data in a Flask app. Pandas handles the table and Matplotlib and Seaborn draw the charts.

## Run locally

Activate a Python virtual environment at the repository root.

    cd data_analyzer
    python -m pip install -r requirements.txt
    python -m flask --app app run

Open http://127.0.0.1:5000/ and upload a file named sample.csv containing these rows.

    month,sales,orders
    Jan,100,5
    Feb,150,6
    Mar,220,11
    Apr,180,9

The sales column totals 650. March should be the highest point in a monthly sales chart.

## Follow a request

[app.py](data_analyzer/app.py) handles uploads, analysis and visualisation. The [templates](data_analyzer/templates) render the upload and results pages. The app saves uploaded files locally, so use synthetic data for a demo.
