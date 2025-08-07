from google.cloud import storage
import pdfplumber, io, traceback

BUCKET_NAME   = "medicare-training"
RAW_PREFIX    = "raw/"
PROC_PREFIX   = "processed/"

client  = storage.Client()
bucket  = client.bucket(BUCKET_NAME)

def extract_text_from_pdf_bytes(data: bytes) -> str:
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)

def process_pdfs():
    blobs = client.list_blobs(BUCKET_NAME, prefix=RAW_PREFIX)

    for blob in blobs:
        if not blob.name.lower().endswith(".pdf"):
            continue

        dest_name = blob.name.replace(RAW_PREFIX, PROC_PREFIX).rsplit(".", 1)[0] + ".txt"
        dest_blob = bucket.blob(dest_name)

        # --- 1. skip if text already exists -------------
        if dest_blob.exists(client):
            print(f"✓  Skipping (already done): {blob.name}")
            continue

        try:
            # --- 2. stream into memory (fine for <100 MB) ---
            pdf_bytes = blob.download_as_bytes()

            # --- 3. extract text --------------------------
            text = extract_text_from_pdf_bytes(pdf_bytes)

            # --- 4. upload result -------------------------
            dest_blob.upload_from_string(text, content_type="text/plain")
            print(f"✅  Processed: {blob.name}  →  {dest_name}")

        except Exception as e:
            print(f"⚠️  Error processing {blob.name}: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    process_pdfs()
