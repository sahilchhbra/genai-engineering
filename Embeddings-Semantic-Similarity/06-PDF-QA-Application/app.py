from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama

from json_generation import prompt

# -----------------------------
# 1. Load PDF
# -------------------------------

pdf_path = "/Users/sahilchhabra/Documents/NCERT-Class-11.pdf"

loader = PyPDFLoader(pdf_path)

documents = loader.load()

print("============== PDF Info =============")

print("Number of pages: ", len(documents))

print("\n============== FIRST PAGE ===================")

print(documents[0].page_content[:500])

print("\n============== METADATA ===================")

print(documents[0].metadata)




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
#  INSPECT CHUNKS
# -----------------------------


# for index, chunk in enumerate(chunks[:3], start=1):
#     print(f"\n============ CHUNK {index} ==============")
#     print("Content:")
#     print(chunk.page_content[:300])
#
#     print("\n Metadata:")
#     print(chunk.metadata)


# -----------------------------
# 4. GENERATE Embeddings
# -----------------------------

embedding_model = OllamaEmbeddings(
    model = "nomic-embed-text"
)

# chunk_texts = [
#     chunk.page_content
#     for chunk in chunks
# ]
#
# embeddings = embedding_model.embed_documents(
#     chunk_texts
# )
#
# print("=============== Embedding INFO ===============")
#
# print("\n Number of embeddings: ", len(embeddings))
# print("Vector dimensions: ", len(embeddings[0]))
# print("First 5 values: ", embeddings[0][:5])




# -----------------------------
# 5. CREATE CHROMA VECTOR STORE and ADD documents to vector store
# -----------------------------


vector_store = Chroma(
    collection_name="pdf_knowledge_base",
    embedding_function=embedding_model
)

batch_size = 50

for start_index in range(0, len(chunks), batch_size):
    batch = chunks[start_index:start_index + batch_size]

    vector_store.add_documents(batch)

    print(
        f"Stored {min(start_index + batch_size, len(documents))}"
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

# -----------------------------
# 7. Asking question
# -----------------------------



query = input("\n Ask a question about physics: ")

retieved_documets = retriever.invoke(query)


# -----------------------------
# 8. Display results
# -----------------------------


# print("\n=============== RETRIEVED CHUNKS ===============")
#
# for index, document in enumerate(retieved_documets, start=1):
#     print(f"\n --- Result {index} ---")
#     print("Content: ")
#     print(document.page_content)
#
#     print("\n Metadata: ")
#     print(document.metadata)



# -----------------------------
# 9. Build Context
# -----------------------------


context = "\n\n".join(
    document.page_content
    for document in retieved_documets
)

# print(context)



# -----------------------------
# 9. CREATE PROMPT
# -----------------------------


prompt = f"""

you are a helpful assistant answering questions
about the provided PDF

Use only the information given in the context to answer the question

if the answer is not present in the context, 
say that the information is not available 
in the provided document.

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


print("========= FINAL ANSWER ==========")
print(response.content)
