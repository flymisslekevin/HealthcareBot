# update_index.py
import io, json, pathlib, tqdm, numpy as np, faiss, ollama
from google.cloud import storage
from transformers import GPT2TokenizerFast

# ---------- CONFIG ----------
BUCKET      = "medicare-training"
SRC_PREFIX  = "clean/"
VEC_DIR     = "vectors"                 # local folder that holds faiss.index + mapping.json
EMB_MODEL   = "nomic-embed-text"        # must match original build
CHUNK_TOK   = 500
OVERLAP     = 50
# -----------------------------

# --- load existing artefacts -----------------------------------
index_path   = f"{VEC_DIR}/faiss.index"
mapping_path = f"{VEC_DIR}/mapping.json"

index   = faiss.read_index(index_path)
mapping = json.load(open(mapping_path))
existing = { m["id"] for m in mapping }      # O(1) skip-set
dim      = index.d                           # 768

print(f"Loaded index: {index.ntotal} vectors  |  mapping: {len(mapping)} entries")

# --- helpers ---------------------------------------------------
gcs       = storage.Client()
bucket    = gcs.bucket(BUCKET)
tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")

def chunk(text):
    ids, out, i = tokenizer.encode(text), [], 0
    while i < len(ids):
        out.append(tokenizer.decode(ids[i:i+CHUNK_TOK]))
        i += CHUNK_TOK - OVERLAP
    return out

# --- iterate over every cleaned txt ----------------------------
new_vecs, new_meta = [], []

for blob in tqdm.tqdm(list(gcs.list_blobs(BUCKET, prefix=SRC_PREFIX)), desc="scanning"):
    if not blob.name.lower().endswith(".txt"):
        continue

    stem      = pathlib.PurePosixPath(blob.name).stem      # e.g. plan_a
    raw_text  = blob.download_as_text()
    passages  = chunk(raw_text)

    for idx, passage in enumerate(passages):
        uid = f"{stem}#{idx}"
        if uid in existing:
            continue            # already embedded

        #  --- embed with Ollama ---
        vec = ollama.embeddings(model=EMB_MODEL, prompt=passage)["embedding"]
        new_vecs.append(vec)
        new_meta.append({
            "id": uid,
            "text": passage,
            "source": blob.name.replace('clean/', '').replace('.txt', '.pdf'),
        })
        existing.add(uid)       # so duplicates within same run are skipped

# --- add to FAISS ----------------------------------------------
if new_vecs:
    arr = np.array(new_vecs, dtype="float32")
    faiss.normalize_L2(arr)
    index.add(arr)
    mapping.extend(new_meta)
    print(f"🟢  Added {len(new_vecs)} new vectors.  Index now {index.ntotal} total.")
else:
    print("No new chunks to embed — index unchanged.")
    exit()

# --- persist back to disk --------------------------------------
faiss.write_index(index, index_path)
with open(mapping_path, "w") as f:
    json.dump(mapping, f)

print("✅  Updated faiss.index and mapping.json")
