-- Edit the next four lines for your account context, then run this file.
-- You can also omit USE statements if your DEMO142 connection already sets them.
USE ROLE <ROLE_NAME>;
USE WAREHOUSE <WAREHOUSE_NAME>;
USE DATABASE <DATABASE_NAME>;
USE SCHEMA <SCHEMA_NAME>;

-- Create or reuse a stage to hold the Streamlit app files
CREATE STAGE IF NOT EXISTS DOCUMENT_AI_STAGE;

-- Upload application files from your local filesystem
PUT file:///.../docai_streamlit/streamlit_app.py @DOCUMENT_AI_STAGE OVERWRITE=TRUE AUTO_COMPRESS=FALSE;
PUT file:///.../docai_streamlit/environment.yml @DOCUMENT_AI_STAGE OVERWRITE=TRUE AUTO_COMPRESS=FALSE;

-- Create or replace the Streamlit app referencing the staged files
CREATE OR REPLACE STREAMLIT DOC_AI_EXTRACTOR
  ROOT_LOCATION = '@DOCUMENT_AI_STAGE'
  MAIN_FILE     = 'streamlit_app.py'
  QUERY_WAREHOUSE = <WAREHOUSE_NAME>;

