# Import python packages
import streamlit as st
from snowflake.snowpark.context import get_active_session
import pypdfium2 as pdfium
import pandas as pd
import os
import io
from PyPDF2 import PdfReader, PdfWriter
from datetime import datetime

st.set_page_config(
    layout="wide"
)

st.title('📄 PDF Range Viewer')

# Get the current credentials
session = get_active_session()

APP_STAGE = "SLED.PUBLIC.PDF_VIEWER_STAGE"
session.sql(f"CREATE STAGE IF NOT EXISTS {APP_STAGE}").collect()

# Local file upload mode
uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded_file is not None:
    # Persist to local tmp
    tmp_path = os.path.join("/tmp", uploaded_file.name)
    file_bytes = uploaded_file.getvalue()
    with open(tmp_path, "wb") as f:
        f.write(file_bytes)

    # Immediately write to the app stage with a unique name
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    object_path = f"uploaded_{ts}_{uploaded_file.name}"
    session.file.put_stream(io.BytesIO(file_bytes), f"@{APP_STAGE}/{object_path}", overwrite=True, auto_compress=False)

    # Open document and allow selecting a page range (no zoom)
    pdf = pdfium.PdfDocument(tmp_path)
    total_pages = len(pdf)
    st.caption(f"Total pages: {total_pages}")
    cols = st.columns(2)
    with cols[0]:
        start_page = st.number_input("Start page (1-based)", min_value=1, max_value=max(1, total_pages), value=1)
    with cols[1]:
        end_page = st.number_input("End page (1-based)", min_value=1, max_value=max(1, total_pages), value=min(5, total_pages))

    if end_page < start_page:
        st.error("End page must be >= start page")
    else:
        # Build a new PDF containing only the selected pages
        reader = PdfReader(tmp_path)
        writer = PdfWriter()
        for i in range(int(start_page) - 1, int(end_page)):
            writer.add_page(reader.pages[i])
        out_buf = io.BytesIO()
        writer.write(out_buf)
        out_buf.seek(0)
        st.download_button(
            label='Download selected pages 📥',
            data=out_buf.getvalue(),
            file_name=f"selected_{int(start_page)}_{int(end_page)}_{uploaded_file.name}",
            mime="application/pdf"
        )

        # Single-page viewer with navigation across the selected range
        total_in_range = int(end_page) - int(start_page) + 1
        range_sig = f"{uploaded_file.name}:{int(start_page)}-{int(end_page)}"
        if st.session_state.get("range_sig") != range_sig:
            st.session_state["range_sig"] = range_sig
            st.session_state["curr_page_idx"] = 0

        curr_idx = st.session_state.get("curr_page_idx", 0)
        curr_idx = max(0, min(curr_idx, total_in_range - 1))
        st.session_state["curr_page_idx"] = curr_idx

        nav = st.columns([1, 2, 1])
        with nav[0]:
            if st.button("◀ Previous", use_container_width=True, disabled=(curr_idx <= 0)):
                st.session_state["curr_page_idx"] = curr_idx - 1
        with nav[1]:
            st.markdown(f"<div style='text-align:center; font-weight:600;'>Page {curr_idx + 1} of {total_in_range}</div>", unsafe_allow_html=True)
        with nav[2]:
            if st.button("Next ▶", use_container_width=True, disabled=(curr_idx >= total_in_range - 1)):
                st.session_state["curr_page_idx"] = curr_idx + 1

        display_idx = (int(start_page) - 1) + st.session_state["curr_page_idx"]
        center_cols = st.columns([1, 2, 1])
        with center_cols[1]:
            bitmap = pdf[display_idx].render(scale=1, rotation=0)
            st.image(bitmap.to_pil(), use_container_width=True)

# Subtle styling for business-friendly UI and an outline around images
st.markdown(
    """
    <style>
      /* Page image outline */
      .stImage img { border: 1px solid #e5e5e5; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }

      /* Prev/Next buttons (all st.button) */
      .stButton > button {
        border-radius: 6px;
        background-color: #2563eb !important; /* blue-600 */
        border-color: #2563eb !important;
        color: #ffffff !important;
      }
      .stButton > button:disabled { opacity: 0.5; }

      /* Download button (st.download_button) */
      div.stDownloadButton > button {
        border-radius: 6px;
        background-color: #16a34a !important; /* green-600 */
        border-color: #16a34a !important;
        color: #ffffff !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.stop()

def get_stages():
    stages = session.sql("SHOW STAGES").collect()
    # Format as a Pandas DataFrame before returning
    return pd.DataFrame(stages)

# Get files from directory table
def get_files(db, schema, stage):
   session.sql(f"""ALTER STAGE "{db}"."{schema}"."{stage}" REFRESH""").collect()
   return session.sql(
       f"""SELECT * FROM DIRECTORY('@"{db}"."{schema}"."{stage}"') 
       WHERE RELATIVE_PATH ILIKE '%.pdf' ORDER BY RELATIVE_PATH ASC"""
   ).to_pandas()

st.info("Upload a PDF to view and select a page range. The file is stored in a dedicated stage for this app.")