import streamlit as st
import pdfplumber
import pandas as pd
import tempfile
from reportlab.platypus import SimpleDocTemplate, Table

st.set_page_config(page_title="PDF Table Extractor", layout="wide")

st.title("📄 PDF Table Extractor Website")
st.write("Upload PDF → Extract tables → Download Excel / CSV / PDF")

uploaded_file = st.file_uploader("Choose PDF file", type=["pdf"])

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        pdf_path = tmp.name

    all_tables = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            tables = page.extract_tables()

            for i, table in enumerate(tables):
                df = pd.DataFrame(table)

                st.subheader(f"Page {page_num+1} - Table {i+1}")
                st.dataframe(df)

                all_tables.append(df)

    if all_tables:
        combined = pd.concat(all_tables, ignore_index=True)

        # Excel
        excel_name = "tables.xlsx"
        with pd.ExcelWriter(excel_name) as writer:
            combined.to_excel(writer, index=False)

        # CSV
        csv_name = "tables.csv"
        combined.to_csv(csv_name, index=False)

        # PDF
        pdf_name = "tables.pdf"
        doc = SimpleDocTemplate(pdf_name)
        data = combined.fillna("").values.tolist()
        data.insert(0, list(combined.columns))
        doc.build([Table(data)])

        col1, col2, col3 = st.columns(3)

        with open(excel_name, "rb") as f:
            col1.download_button(
                "Download Excel",
                f,
                file_name=excel_name
            )

        with open(csv_name, "rb") as f:
            col2.download_button(
                "Download CSV",
                f,
                file_name=csv_name
            )

        with open(pdf_name, "rb") as f:
            col3.download_button(
                "Download PDF",
                f,
                file_name=pdf_name
            )