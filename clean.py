from google.cloud import storage
import re, html, pathlib, traceback

# ------------ CONFIG ------------
BUCKET      = "medicare-training"
SRC_PREFIX  = "processed/"   # input .txt
DST_PREFIX  = "clean/"       # output .txt
# --------------------------------

client = storage.Client()
bucket = client.bucket(BUCKET)

def basic_clean(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)               # collapse whitespace
    text = re.sub(r"Page \d+ of \d+", " ", text)   # footer pattern
    return text.strip()

def clean_all():
    blobs = client.list_blobs(BUCKET, prefix=SRC_PREFIX)

    for blob in blobs:
        if not blob.name.lower().endswith(".txt"):
            continue

        rel_path = pathlib.PurePosixPath(blob.name).relative_to(SRC_PREFIX)
        dst_name = f"{DST_PREFIX}{rel_path}"
        dst_blob = bucket.blob(dst_name)

        # --------- 1. skip if already cleaned ----------
        if dst_blob.exists(client):
            print(f"✓  Skipping (already clean): {blob.name}")
            continue

        try:
            # --------- 2. download & clean -------------
            raw_text = blob.download_as_text()          # memory-safe for normal PDFs
            cleaned  = basic_clean(raw_text)

            # --------- 3. upload result ---------------
            dst_blob.upload_from_string(cleaned, content_type="text/plain")
            print(f"✅  Cleaned: {blob.name}  →  {dst_name}")

        except Exception as e:
            print(f"⚠️  Error on {blob.name}: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    clean_all()
