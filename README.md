
# CSV Header Order Editor

A beginner-friendly Python Streamlit application to rearrange CSV columns.

## Features

- Upload CSV files.
- View CSV data in a table.
- Display original column order.
- Move columns up and down.
- Preview reordered columns.
- Reset original order.
- Download the reordered CSV.
- Download a sample CSV.
- Handle empty files and duplicate headers.
- Keep the original uploaded file unchanged.

## Requirements

- Python 3.9 or newer.
- Streamlit.
- Pandas.

## Installation

Open the terminal inside this project folder.

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## How to use

1. Upload a CSV file.
2. View its column headers.
3. Use Move Up and Move Down.
4. Check the live preview.
5. Use Reset Order if needed.
6. Download the reordered CSV.

## Original File Safety

The application reads the uploaded file without modifying it. The reordered CSV is downloaded as a separate file.
