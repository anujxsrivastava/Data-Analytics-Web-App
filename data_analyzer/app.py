from flask import Flask, request, render_template, redirect, url_for, session
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['STATIC_FOLDER'] = 'static/'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)
    if file and file.filename.endswith('.csv'):
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        session['filename'] = file.filename
        df = pd.read_csv(filepath)
        columns = df.columns.tolist()
        return render_template('analysis.html', filename=file.filename, columns=columns)
    return redirect(request.url)

def get_shape(df):
    return f"Dataset Shape: {df.shape[0]} rows × {df.shape[1]} columns"

def get_missing(df):
    return df.isnull().sum().to_string()

def get_duplicates(df):
    return f"Number of duplicate rows: {df.duplicated().sum()}"

def get_columns(df):
    return df.dtypes.to_string()

def get_summary(df):
    return df.describe().to_html(), 'table'

def get_head(df):
    return df.head().to_html(), 'table'

def get_tail(df):
    return df.tail().to_html(), 'table'

def get_outliers(df):
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    outliers = {}
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers[col] = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
    return pd.Series(outliers).to_string()

@app.route('/analyze/<filename>', methods=['POST'])
def analyze(filename):
    action = request.form.get('action')
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    df = pd.read_csv(filepath)
    columns = df.columns.tolist()

    actions = {
        'shape': get_shape,
        'missing': get_missing,
        'duplicates': get_duplicates,
        'columns': get_columns,
        'summary': get_summary,
        'head': get_head,
        'tail': get_tail,
        'outliers': get_outliers
    }

    if action in actions:
        if action in ['summary', 'head', 'tail']:
            result, result_type = actions[action](df)
        else:
            result = actions[action](df)
            result_type = 'text'
    else:
        result = None
        result_type = 'text'

    return render_template('analysis.html', filename=filename, columns=columns, result=result, result_type=result_type)

def plot_histogram(df, column, plot_path):
    # Ensure the target directory exists
    os.makedirs(os.path.dirname(plot_path), exist_ok=True)
    plt.figure(figsize=(10, 6))
    if column in df.columns and df[column].dtype in ['int64', 'float64']:
        df[column].hist(bins=30)
        plt.title(f'Histogram of {column}')
        plt.xlabel(column)
        plt.ylabel('Frequency')
    else:
        plt.text(0.5, 0.5, 'Selected column is not numeric', ha='center', va='center')
    plt.savefig(plot_path)
    plt.close()

def plot_correlation(df, plot_path):
    # Ensure the target directory exists
    os.makedirs(os.path.dirname(plot_path), exist_ok=True)
    plt.figure(figsize=(10, 6))
    numeric_df = df.select_dtypes(include=[np.number])
    if not numeric_df.empty:
        sns.heatmap(numeric_df.corr(), annot=True, cmap='coolwarm')
        plt.title('Correlation Heatmap')
    else:
        plt.text(0.5, 0.5, 'No numeric columns for correlation', ha='center', va='center')
    plt.savefig(plot_path)
    plt.close()

def plot_bar(df, column, plot_path):
    # Ensure the target directory exists
    os.makedirs(os.path.dirname(plot_path), exist_ok=True)
    plt.figure(figsize=(10, 6))
    if column in df.columns and df[column].dtype == 'object':
        df[column].value_counts().plot(kind='bar')
        plt.title(f'Bar Chart of {column}')
        plt.xlabel(column)
        plt.ylabel('Count')
    else:
        plt.text(0.5, 0.5, 'Selected column is not categorical', ha='center', va='center')
    plt.savefig(plot_path)
    plt.close()

@app.route('/visualize/<filename>', methods=['POST'])
def visualize(filename):
    viz = request.form.get('viz')
    column = request.form.get('column')
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    df = pd.read_csv(filepath)
    columns = df.columns.tolist()

    # Build an absolute path to the static images folder to avoid relative path issues
    images_dir = os.path.join(app.root_path, app.config.get('STATIC_FOLDER', 'static/'), 'images')
    os.makedirs(images_dir, exist_ok=True)
    plot_path = os.path.join(images_dir, f'{filename}_{viz}_{column}.png')

    if viz == 'histogram':
        plot_histogram(df, column, plot_path)
    elif viz == 'correlation':
        plot_correlation(df, plot_path)
    elif viz == 'bar':
        plot_bar(df, column, plot_path)

    result = f'images/{filename}_{viz}_{column}.png'
    result_type = 'image'

    return render_template('analysis.html', filename=filename, columns=columns, result=result, result_type=result_type)

if __name__ == '__main__':
    app.run(debug=True)
