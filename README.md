# HealthcareBot
AI Bot that is "Expert" on Healthcare via RAG technique

Google cloud storage ecosystem (just basic storage)

```
your-project/
├── __pycache__/                  # Python bytecode cache (can be ignored)
├── batch_results_3.json         # Output from batch processing round 3
├── batch_results_4.json         # Output from batch processing round 4
├── batch_results_5.json         # Output from batch processing round 5
├── batch_results_6.json         # Output from batch processing round 6
├── batch_results_7.json         # Output from batch processing round 7
├── batch.py                     # Main batch processing script (54 questions about general healthcare/medicare)
├── batches_test.py              # Script to test batching score
├── build_local_index.py         # Builds FAISS index from processed vectors
├── check_mapping.py             # CLI tool to search mapping.json for text (ignore)
├── clean.py                     # Script for cleaning/preprocessing text
├── processText.py               # Text processing
├── rag_local.py                 # Main RAG interface for asking individual questions
├── README.md                    # Project documentation
├── round1/                      # Folder for pdf inputs round 1
├── round2/                      # Folder for pdf inputs round 2
├── round3/                      # Folder for pdf inputs round 3
└── vectors/                     # Vector storage and index
    ├── faiss.index              # FAISS binary index file
    └── mapping.json             # Maps index entries to original text chunks
```

## LLM Model Notes
2 main parameters for speed and accuracy: 1. LLM model and 2. top_K (number of vectors that are returned and processed)

For LLM model, mistral is pretty accurate, but very slow
and high computation (high GPU and CPU usage), no hallucinations
phi is best LLM model: fast and accurate, but struggles with hallucinations

top_K is how many vectors the vector search will return and feed into the LLM model

top_K = 4 vectors works fine with mistral, but slows it down heavily.

top_K = 4 vectors for phi is too much, causes lots of hallucinations

stick to top_K = 2 for phi for accurate and fast answers (much less halucinations)

## Batch Results for 54 questions:
3: mistral, top_K = 4. 93% accuracy, 1 hour run time, 0 hallucinations

4: phi3:mini, top_K = 4, 87% accuracy, 27 min run time, 0 hallucinations

5: phi, top_K = 4, 100% accuracy, 50 min run time, 33 hallucinations

6: phi, top_K = 2, 96% accuracy, 16 min run time, 7 hallucinations (BEST ONE)

7: phi, tok_K = 3, 96% accuracy, 30 min run time, 13 hallucinations

## Uploads:
use ollama with $ollama serve

upload LLM models (mistral, phi3:mini, phi, etc.) with $ollama pull [insert model name]

IE: $ollama pull phi

## Other Notes:
Test with batch.py (just a wrapper for rag_local.py)

Adding more pdf's or documents is easily done by
adding documents to google cloud storage

For higher accuracy, look into MedLM via Google Vertex API
