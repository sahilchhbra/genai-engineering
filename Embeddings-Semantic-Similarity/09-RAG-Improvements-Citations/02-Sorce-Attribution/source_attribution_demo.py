from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

pdf_path = "/Users/sahilchhabra/Documents/NCERT-Class-11.pdf"

loader = PyPDFLoader(pdf_path)

documents = loader.load()


print("\n ========== First document ===========")
print(documents[0].page_content[:500])


print("\n ========== Document Metadata ==============")
print(documents[0].metadata)



splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
)


chunks = splitter.split_documents(documents)

print("============== PDF Info =============")

print("Total documents: ", len(documents))
print("\n Total chunks: ", len(chunks))

print("\n ========== First Chunk ===========")
print(chunks[0].page_content[:300])

print("\n ========== first Chunk Metadata ==============")
print(chunks[0].metadata)