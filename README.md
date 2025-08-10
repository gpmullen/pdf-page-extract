## Building a PDF Range Viewer in Streamlit on Snowflake — and why it matters for Document AI

If you’ve ever tried to work with a truly massive PDF, you know the feeling: it’s like standing in front of a library shelf that runs the length of a city block. You rarely need the entire shelf. You need one chapter, one table, one exhibit—right now. This Streamlit-in-Snowflake app turns that reality into a smooth experience: upload a document, select the pages that matter, page through them one at a time, and download exactly that slice as a new PDF. At the same time, the original upload is saved to a dedicated Snowflake stage so your downstream workflows can pick it up automatically.

This isn’t just convenience. Snowflake Document AI has sensible limits—documents up to 125 pages, and table extraction answers up to 2048 tokens—that reward focus. By carving a giant file into meaningful slices, you improve quality, reduce cost, and move faster. See Snowflake’s guidance on preparing documents and limitations here: [Prepare your documents for Document AI](https://docs.snowflake.com/en/user-guide/snowflake-cortex/document-ai/preparing-documents) and [Known limitations to Document AI](https://docs.snowflake.com/en/user-guide/snowflake-cortex/document-ai/limitations).

### What the app does

You open the app in Snowsight and upload a PDF. The app stores it temporarily on the Snowflake compute host for immediate rendering and also writes a copy to a dedicated stage (`SLED.PUBLIC.PDF_VIEWER_STAGE`) using a unique name. It detects the number of pages and lets you enter a start page and an end page. Navigation buttons flip a single-page viewer forward and backward, so you can review content like you’re turning the pages of a book. When you’re ready, click the download button to receive a new PDF that contains only the selected range.

Behind the scenes, two libraries power the experience. We use `pypdfium2` to turn each page into an image for display—think of it like a reliable projector that renders each page crisply and quickly. For the actual extraction and assembly of the subset file, we use `PyPDF2`, which is a dependable toolkit for lifting specific pages and writing a clean, new PDF. The combination keeps the interface snappy while producing a faithful, portable result.

### Why this is useful for Document AI

Imagine a 3,000‑page contract where only the pricing appendix (pages 101–150) matters today. Document AI limits the size of what you can submit at once; it also returns table extraction answers up to 2048 tokens. Treat the model like a subject-matter expert with limited attention: give it exactly the segment that’s relevant. This app helps you isolate that segment in seconds and store or download it for extraction. You can repeat as needed for other segments, then merge or analyze results later.

### From ad hoc to automated

Today you upload, review, and download manually. Tomorrow you can bake the same logic into a pipeline. Because uploads are written to a named stage, they can be discovered by directory tables or orchestrated with tasks and procedures. A headless flow might watch for newly uploaded PDFs, produce compliant 50–125‑page slices with `PyPDF2`, push each slice through Document AI, and land results in tables for analysts. It’s the difference between skimming a binder at your desk and running a document factory overnight.

### Design choices, explained

We opted for `pypdfium2` for rendering because it’s fast and predictable at turning pages into pixels—ideal for a viewer. We use `PyPDF2` for page extraction and output because it’s straightforward, well‑known, and reliable for building new PDFs in memory. A dedicated stage (`SLED.PUBLIC.PDF_VIEWER_STAGE`) keeps app artifacts organized and easy to secure with simple grants as your audience grows. The result is a viewer that feels like a reading lamp and a hole‑punch in one: illuminate what you need, then clip out exactly those pages.

### Scenarios to consider

Legal teams can zero in on exhibits and amendments without passing around the full contract. Finance can isolate notes and schedules from yearly filings. Healthcare operations can review a specific encounter range while preserving PHI workflows. Procurement can extract pricing tables from RFPs for downstream normalization. In each case, you move from “everything, everywhere” to “just what’s needed,” which is exactly how humans—and AI—work best.

### Deploying and running

The Streamlit app lives at `docai_streamlit/streamlit_app.py`. Create the Streamlit object in your Snowflake account, point it at the staged files, and open it in Snowsight. Streamlit in Snowflake supports `st.file_uploader` natively, so the upload experience is seamless. If you’re new to Streamlit in Snowflake, the official getting‑started guide is a helpful primer: [Build your first Streamlit in Snowflake app](https://docs.snowflake.com/en/developer-guide/streamlit/getting-started). Snowflake’s release notes are also useful to track evolving capabilities like multi‑file editing and improved inputs: [Streamlit in Snowflake release notes](https://docs.snowflake.com/en/release-notes/streamlit-in-snowflake).

### Acknowledgements

This project drew inspiration from Andrew Kim’s excellent reference app for viewing PDFs in Streamlit on Snowflake. If you’re exploring variations on PDF viewing, start there—it’s a great foundation: [Viewing PDFs in Streamlit in Snowflake (Andrew Kim, Snowflake‑Labs)](https://github.com/Snowflake-Labs/snowflake-demo-streamlit/tree/main/Viewing%20PDFs%20in%20Streamlit%20in%20Snowflake).

### Where to take it next

Layer on directory tables to catalog staged files, add presigned links for sharing subsets with non‑Snowflake users, or wire this into a Document AI triage flow that tracks which segments were processed and when. Over time, you can build a compact, governed pipeline that treats long PDFs like a well‑indexed library: easy to browse, easy to extract, and easy to learn from.

