
import csv
import io
from collections import Counter

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="CSV Header Order Editor",
    page_icon="📊",
    layout="wide"
)

st.title("📊 CSV Header Order Editor")
st.write("Upload a CSV, rearrange its columns, preview the result, and download a new file.")
st.info("Your original uploaded file is never modified.")


def unique_headers(headers):
    """Give duplicate headers unique internal names."""
    counts = Counter()
    result = []

    for header in headers:
        name = header.strip() or "Unnamed column"
        counts[name] += 1
        if counts[name] > 1:
            result.append(f"{name} ({counts[name]})")
        else:
            result.append(name)

    return result


def read_csv_file(file_bytes):
    """Read CSV content while preserving duplicate headers."""
    text = file_bytes.decode("utf-8-sig")

    try:
        dialect = csv.Sniffer().sniff(
            text[:4096], delimiters=",;\t|"
        )
    except csv.Error:
        dialect = csv.excel

    rows = list(csv.reader(io.StringIO(text), dialect))

    if not rows or not any(cell.strip() for cell in rows[0]):
        raise ValueError("The CSV file is empty or has no headers.")

    original_headers = rows[0]
    if not original_headers:
        raise ValueError("No column headers were found.")

    width = len(original_headers)
    data = []

    for row in rows[1:]:
        row = row[:width]
        row += [""] * (width - len(row))
        data.append(row)

    internal_headers = unique_headers(original_headers)
    dataframe = pd.DataFrame(data, columns=internal_headers)

    return dataframe, original_headers, internal_headers


sample_data = (
    "Name,Department,City\n"
    "Ravi,IT,Chennai\n"
    "Priya,HR,Kavali\n"
    "Ravi,IT,Hyderabad\n"
    "Priya,HR,Kavali\n"
)

st.download_button(
    "⬇️ Download Sample CSV",
    sample_data,
    file_name="sample.csv",
    mime="text/csv"
)

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Upload a CSV file or download the sample CSV to get started.")
    st.stop()

try:
    file_bytes = uploaded_file.getvalue()

    if not file_bytes.strip():
        st.error("The uploaded file is empty.")
        st.stop()

    signature = (
        uploaded_file.name,
        len(file_bytes),
        hash(file_bytes)
    )

    if st.session_state.get("file_signature") != signature:
        dataframe, original_headers, internal_headers = read_csv_file(
            file_bytes
        )

        st.session_state.dataframe = dataframe
        st.session_state.original_headers = original_headers
        st.session_state.internal_headers = internal_headers
        st.session_state.column_order = list(internal_headers)
        st.session_state.file_signature = signature

except UnicodeDecodeError:
    st.error("Please upload a UTF-8 encoded CSV file.")
    st.stop()
except (csv.Error, ValueError) as error:
    st.error(f"Unable to read the CSV file: {error}")
    st.stop()
except Exception as error:
    st.error(f"An error occurred: {error}")
    st.stop()


def move_up(index):
    order = st.session_state.column_order
    if index > 0:
        order[index - 1], order[index] = (
            order[index],
            order[index - 1]
        )


def move_down(index):
    order = st.session_state.column_order
    if index < len(order) - 1:
        order[index], order[index + 1] = (
            order[index + 1],
            order[index]
        )


dataframe = st.session_state.dataframe
order = st.session_state.column_order

st.subheader("File information")

first, second = st.columns(2)
first.metric("Total rows", len(dataframe))
second.metric("Total columns", len(order))

st.subheader("1. Arrange your columns")
st.write("Use the buttons to change the column order.")

for index, column in enumerate(order):
    original_index = st.session_state.internal_headers.index(column)
    original_name = st.session_state.original_headers[original_index]

    name_col, up_col, down_col = st.columns([6, 1, 1])

    name_col.write(f"**{index + 1}. {original_name}**")

    with up_col:
        st.button(
            "↑ Up",
            key=f"up_{index}",
            disabled=index == 0,
            on_click=move_up,
            args=(index,)
        )

    with down_col:
        st.button(
            "↓ Down",
            key=f"down_{index}",
            disabled=index == len(order) - 1,
            on_click=move_down,
            args=(index,)
        )

if len(set(st.session_state.original_headers)) < len(
    st.session_state.original_headers
):
    st.warning(
        "Duplicate column names were found. "
        "They are kept as separate columns and can be moved independently."
    )

if st.button("↩ Reset Order"):
    st.session_state.column_order = list(
        st.session_state.internal_headers
    )
    st.success("Original column order restored.")
    st.rerun()

st.divider()

st.subheader("2. Live CSV Preview")

reordered = dataframe[st.session_state.column_order]

display_data = reordered.copy()
display_data.columns = [
    st.session_state.original_headers[
        st.session_state.internal_headers.index(column)
    ]
    for column in st.session_state.column_order
]

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True
)

st.subheader("3. Download your CSV")

output = io.StringIO()
writer = csv.writer(output)

writer.writerow(display_data.columns)
writer.writerows(reordered.itertuples(index=False, name=None))

st.download_button(
    "⬇️ Download Reordered CSV",
    data=output.getvalue().encode("utf-8-sig"),
    file_name="reordered_" + uploaded_file.name,
    mime="text/csv",
    type="primary"
)

st.success("Your reordered CSV is ready to download!")
