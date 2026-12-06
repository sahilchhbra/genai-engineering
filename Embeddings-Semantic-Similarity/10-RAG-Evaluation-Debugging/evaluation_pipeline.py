
import json
import re
import sys
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from sentence_transformers import CrossEncoder


# ============================================================
# 1. IMPORT DATASET
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(
    0,
    str(BASE_DIR / "01-Evaluation-Dataset")
)

from evaluation_dataset import evaluation_dataset


# ============================================================
# 2. CONFIGURATION
# ============================================================

PDF_PATH = Path.home() / "Documents" / "NCERT-Class-11.pdf"

EMBEDDING_MODEL = "nomic-embed-text"
GENERATION_MODEL = "qwen2.5:3b"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

TOP_K = 20
FINAL_TOP_K = 5

REPORT_PATH = BASE_DIR / "evaluation_report.json"

STOP_WORDS = {
    "the", "is", "a", "an", "and", "or", "of",
    "to", "in", "on", "for", "with", "by", "from",
    "what", "which", "who", "how", "why", "does",
    "do", "it", "this", "that", "these", "those",
    "be", "are", "was", "were", "as", "at", "its",
    "their", "they", "them", "can", "will", "has",
    "have", "had", "about", "between", "any"
}


# ============================================================
# 3. TEXT PROCESSING AND METRICS
# ============================================================

def tokenize(text):
    words = re.findall(r"[a-zA-Z0-9]+", str(text).lower())

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    }


def calculate_precision_recall(reference, predicted):

    reference_tokens = tokenize(reference)
    predicted_tokens = tokenize(predicted)

    if not predicted_tokens or not reference_tokens:
        return 0.0, 0.0

    common_tokens = reference_tokens & predicted_tokens

    precision = len(common_tokens) / len(predicted_tokens)
    recall = len(common_tokens) / len(reference_tokens)

    return precision, recall


def calculate_f1(precision, recall):

    if precision + recall == 0:
        return 0.0

    return 2 * precision * recall / (precision + recall)


def evaluate_retrieval(reference_context, retrieved_context):

    precision, recall = calculate_precision_recall(
        reference_context,
        retrieved_context
    )

    return {
        "context_precision": round(precision, 4),
        "context_recall": round(recall, 4)
    }


def evaluate_faithfulness(answer, retrieved_context):

    precision, recall = calculate_precision_recall(
        retrieved_context,
        answer
    )

    score = calculate_f1(precision, recall)

    return round(score, 4)


def evaluate_answer_relevancy(answer, ground_truth):

    precision, recall = calculate_precision_recall(
        ground_truth,
        answer
    )

    score = calculate_f1(precision, recall)

    return round(score, 4)


# ============================================================
# 4. LOAD PDF
# ============================================================

print("\n========== PDF INFORMATION ==========")

if not PDF_PATH.exists():
    raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

loader = PyPDFLoader(str(PDF_PATH))
documents = loader.load()

print(f"Number of pages: {len(documents)}")


# ============================================================
# 5. SPLIT DOCUMENTS
# ============================================================

print("\n========== TEXT SPLITTER ==========")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP
)

chunks = splitter.split_documents(documents)

print(f"Total chunks: {len(chunks)}")


# ============================================================
# 6. CREATE VECTOR STORE
# ============================================================

print("\n========== VECTOR STORE ==========")

embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL
)

vector_store = Chroma(
    collection_name="rag_evaluation_final",
    embedding_function=embeddings
)

for start in range(0, len(chunks), 50):

    vector_store.add_documents(
        chunks[start:start + 50]
    )

print(f"Total chunks stored: {len(chunks)}")


# ============================================================
# 7. HYBRID RETRIEVAL
# ============================================================

print("\n========== HYBRID RETRIEVER ==========")

bm25_retriever = BM25Retriever.from_documents(
    chunks,
    k=TOP_K
)

vector_retriever = vector_store.as_retriever(
    search_kwargs={"k": TOP_K}
)

hybrid_retriever = EnsembleRetriever(
    retrievers=[
        bm25_retriever,
        vector_retriever
    ],
    weights=[0.5, 0.5]
)

print("BM25 retrieval: Enabled")
print("Vector retrieval: Enabled")
print("Hybrid retrieval: Enabled")


# ============================================================
# 8. LOAD RERANKER AND LLM
# ============================================================

print("\n========== LOADING MODELS ==========")

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

llm = ChatOllama(
    model=GENERATION_MODEL,
    temperature=0
)

print("CrossEncoder loaded successfully")
print("Ollama model loaded")


# ============================================================
# 9. RAG PIPELINE
# ============================================================

def run_rag(question):

    retrieved_docs = hybrid_retriever.invoke(question)

    print(f"\nRetrieved documents: {len(retrieved_docs)}")

    if not retrieved_docs:
        return "", "", []

    # Remove duplicate chunks
    unique_docs = []
    seen = set()

    for doc in retrieved_docs:

        key = (
            doc.metadata.get("source"),
            doc.metadata.get("page"),
            doc.page_content
        )

        if key not in seen:
            seen.add(key)
            unique_docs.append(doc)

    # Rerank documents
    pairs = [
        (question, doc.page_content)
        for doc in unique_docs
    ]

    scores = reranker.predict(
        pairs,
        batch_size=4
    )

    ranked_docs = sorted(
        zip(unique_docs, scores),
        key=lambda item: item[1],
        reverse=True
    )

    top_documents = ranked_docs[:FINAL_TOP_K]

    print("\n========== RERANKED DOCUMENTS ==========")

    for rank, (doc, score) in enumerate(top_documents, 1):

        page = doc.metadata.get("page", 0) + 1

        print(
            f"Rank {rank} | Score: {score:.4f} | Page: {page}"
        )

    # Build context
    context_parts = []

    for doc, score in top_documents:

        page = doc.metadata.get("page", 0) + 1

        context_parts.append(
            f"[Page {page}]\n{doc.page_content}"
        )

    context = "\n\n".join(context_parts)

    print("\n========== RETRIEVED CONTEXT ==========")
    print(context)

    # Generate answer
    prompt = f"""
You are a helpful physics assistant.

Answer the question using the provided context.

Instructions:
- Give a direct and clear answer.
- Use the context as your primary source.
- Do not invent unsupported facts.
- If the context is insufficient, mention that.

Context:
{context}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    answer = response.content

    print("\n========== GENERATED ANSWER ==========")
    print(answer)

    return context, answer, top_documents


# ============================================================
# 10. RUN EVALUATION
# ============================================================

print("\n========== STARTING RAG EVALUATION ==========")

results = []

metric_totals = {
    "context_precision": [],
    "context_recall": [],
    "faithfulness": [],
    "answer_relevancy": []
}

for index, item in enumerate(evaluation_dataset, 1):

    question = item["question"]

    ground_truth = item.get("ground_truth", "")
    reference_context = item.get("reference_context", "")

    print("\n" + "=" * 65)
    print(f"\nEvaluating Question {index}: {question}")

    context, answer, top_documents = run_rag(question)

    if not answer:
        print("No answer generated. Skipping.")
        continue

    # Retrieval evaluation
    retrieval_metrics = evaluate_retrieval(
        reference_context,
        context
    )

    # Generation evaluation
    faithfulness = evaluate_faithfulness(
        answer,
        context
    )

    answer_relevancy = evaluate_answer_relevancy(
        answer,
        ground_truth
    )

    scores = {
        **retrieval_metrics,
        "faithfulness": faithfulness,
        "answer_relevancy": answer_relevancy
    }

    print("\n========== EVALUATION RESULTS ==========")

    for metric, score in scores.items():

        print(f"{metric.replace('_', ' ').title()}: {score:.4f}")

        metric_totals[metric].append(score)

    # Sources
    sources = []

    for doc, score in top_documents:

        sources.append({
            "source": doc.metadata.get("source", "Unknown"),
            "page": doc.metadata.get("page", 0) + 1,
            "reranker_score": round(float(score), 4)
        })

    results.append({

        "question": question,

        "ground_truth": ground_truth,

        "generated_answer": answer,

        "retrieved_context": context,

        "retrieved_sources": sources,

        "metrics": scores
    })


# ============================================================
# 11. CALCULATE AVERAGES
# ============================================================

average_metrics = {}

for metric, values in metric_totals.items():

    average_metrics[metric] = (
        round(sum(values) / len(values), 4)
        if values else 0.0
    )


# ============================================================
# 12. DISPLAY FINAL REPORT
# ============================================================

print("\n" + "=" * 65)
print("========== FINAL RAG EVALUATION REPORT ==========")

print(f"Total questions evaluated: {len(results)}")

for metric, score in average_metrics.items():

    print(
        f"Average {metric.replace('_', ' ').title()}: "
        f"{score:.4f}"
    )


# ============================================================
# 13. SAVE REPORT
# ============================================================

evaluation_report = {

    "total_questions": len(results),

    "average_metrics": average_metrics,

    "evaluation_method": (
        "Simplified lexical-overlap metrics for educational demonstration"
    ),

    "results": results
}

with open(REPORT_PATH, "w", encoding="utf-8") as file:

    json.dump(
        evaluation_report,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\n========== REPORT SAVED ==========")
print(REPORT_PATH)
print("\nEvaluation completed successfully.")
