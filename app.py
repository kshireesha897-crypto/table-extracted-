import streamlit as st
import pdfplumber
import pandas as pd
import tempfile

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape

st.set_page_config(page_title="PDF Table Extractor", layout="wide")

st.title("📄 PDF Table Extractor Website")
st.write("Upload PDF → Extract tables → Download Excel / CSV / PDF")

uploaded_file = st.file_uploader(
    "Choose PDF file",
    type=["pdf"]
)

if uploaded_file:
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as tmp:
        tmp.write(uploaded_file.read())
        pdf_path = tmp.name

    all_tables = []

    # Extract tables
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            tables = page.extract_tables()

            for i, table in enumerate(tables):
                df = pd.DataFrame(table)

                st.subheader(
                    f"Page {page_num+1} - Table {i+1}"
                )
                st.dataframe(df)

                all_tables.append(df)

    if all_tables:
        combined = pd.concat(
            all_tables,
            ignore_index=True
        )

        # -----------------------
        # Excel download
        # -----------------------
        excel_name = "tables.xlsx"

        with pd.ExcelWriter(excel_name) as writer:
            combined.to_excel(
                writer,
                index=False
            )

        # -----------------------
        # CSV download
        # -----------------------
        csv_name = "tables.csv"
        combined.to_csv(
            csv_name,
            index=False
        )

        # -----------------------
        # PDF download (FIXED)
        # -----------------------
        pdf_name = "tables.pdf"

        doc = SimpleDocTemplate(
            pdf_name,
            pagesize=landscape(A4),
            rightMargin=20,
            leftMargin=20,
            topMargin=20,
            bottomMargin=20
        )

        # Convert dataframe to strings
        data = (
            combined
            .fillna("")
            .astype(str)
            .values
            .tolist()
        )

        # Add headers
        data.insert(
            0,
            list(combined.columns)
        )

        # Equal column widths
        num_cols = len(data[0])
        page_width = landscape(A4)[0] - 40
        col_widths = [
            page_width / num_cols
        ] * num_cols

        table = Table(
            data,
            colWidths=col_widths,
            repeatRows=1
        )

        table.setStyle(
            TableStyle([
                (
                    'BACKGROUND',
                    (0, 0),
                    (-1, 0),
                    colors.grey
                ),
                (
                    'TEXTCOLOR',
                    (0, 0),
                    (-1, 0),
                    colors.whitesmoke
                ),
                (
                    'GRID',
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.black
                ),
                (
                    'FONTSIZE',
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    'WORDWRAP',
                    (0, 0),
                    (-1, -1),
                    True
                ),
            ])
        )

        doc.build([table])

        # -----------------------
        # Download buttons
        # -----------------------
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