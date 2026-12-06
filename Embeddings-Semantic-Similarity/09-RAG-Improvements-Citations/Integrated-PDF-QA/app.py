import os
import re

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama

from sentence_transformers import CrossEncoder


# -----------------------------
# 1. Load PDF
# -------------------------------

pdf_path = "/Users/sahilchhabra/Documents/NCERT-Class-11.pdf"

loader = PyPDFLoader(pdf_path)

documents = loader.load()

print("============== PDF Info =============")

print("Number of pages: ", len(documents))





# -----------------------------
# 2. TEXT SPLITTER
# -----------------------------


splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
)

# -----------------------------
# 3. SPLIT DOCUMENTS
# -----------------------------


chunks = splitter.split_documents(documents)
print("\n Number of chunks: ", len(chunks))



# -----------------------------
# 4. GENERATE Embeddings
# -----------------------------

embedding_model = OllamaEmbeddings(
    model = "nomic-embed-text"
)


# -----------------------------
# 5. CREATE CHROMA VECTOR STORE and ADD documents to vector store
# -----------------------------


vector_store = Chroma(
    collection_name="pdf_knowledge_base_reranked",
    embedding_function=embedding_model
)

batch_size = 50

for start_index in range(0, len(chunks), batch_size):
    batch = chunks[start_index:start_index + batch_size]

    vector_store.add_documents(batch)

    print(
        f"Stored {min(start_index + batch_size, len(chunks))}"
        f" / {len(chunks)} chunks"
    )



print("\n=============== VECTOR STORE INFO ===============")
print("Documents Stored: ", vector_store._collection.count())




# -----------------------------
# 6. CREATE RETRIEVER
# -----------------------------


retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 20
    }
)

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


# -----------------------------
# 7. Asking question
# -----------------------------



query = input("\n Ask a question about physics: ")

retrived_documents = retriever.invoke(query)



print("\nINITIAL RETRIEVAL RESULTS")
print("Retrived Documents: ", len(retrived_documents))

document_pairs = [
    [query, document.page_content]
    for document in retrived_documents
]

scores = reranker.predict(document_pairs)

ranked_results = list(zip(retrived_documents, scores))


ranked_results.sort(key=lambda item: item[1], reverse=True)


top_documents = ranked_results[:5]


# print("\n =============== RANKED RESULTS ==============")
#
#
#
# for index, (document, score) in enumerate(top_documents, start=1):
#     print(f"\n Rank: {index}")
#     print("Relevance Score: ", round(float(score), 4))
#     print("Page: ", document.metadata.get("page", "unknown") + 1)
#     print("Content: ", document.page_content[:200])






# -----------------------------
# 9. Build Context
# -----------------------------

context_parts = []
source_references={}


for index, (document, score) in enumerate(top_documents, start=1):
    source_id = f"S{index}"
    source_path = document.metadata.get("source", "unknown")
    page = document.metadata.get("page")

    page_number = page+1 if isinstance(page, int) else "unknown"

    source_name = os.path.basename(source_path)

    source_references[source_id] = {
        "source": source_name,
        "page": page_number
    }

    context_parts.append(
        f"""
        [{source_id}]
        Source: {source_name}
        Page: {page_number}
        
        Content:
        {document.page_content}
        """
    )



context = "\n\n".join(context_parts)


# -----------------------------
# 9. CREATE PROMPT
# -----------------------------


prompt = f"""

you are a helpful assistant answering questions
using the provided PDF context


Follow the rules carefully:

1. Answer using only the provided context.
2. Do not use outside knowledge
3. if the answer is not present in the context, clearly say that the information is not available 
    in the provided document.
4. whenver you use information from a source,
cite its source label, such as [S1] or [S2].
5. Only use dource labels that are actually present in the provided context.
6. Never invent source labels, filenames or page numbers.


Context:
{context}

Question:
{query}

Answer:
"""


llm = ChatOllama(
    model="qwen2.5:3b",
)

response = llm.invoke(prompt)

answer = response.content

print("========= FINAL ANSWER ==========")
print(answer)

citations_ids = set(
    re.findall(r"\[(S\d+)\]", answer)
)

valid_citations_ids = sorted(
    citations_ids.intersection(source_references.keys()),
    key=lambda source_id: int(source_id[1:])
)

print("\n========= Sources =================")

if valid_citations_ids:
    for source_id in valid_citations_ids:
        reference = source_references[source_id]

        print(f"\n[{source_id}]")
        print("File: ", reference["source"])
        print("Page: ", reference["page"])
else:
    print("No valid sources were found in the answer")