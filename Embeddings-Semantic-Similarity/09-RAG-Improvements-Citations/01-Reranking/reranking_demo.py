from sentence_transformers import CrossEncoder

documents = [

    "Python is a high-level, interpreted programming language known for its readability.",

    "It is widely used in data science, web development, and automation.",

    "Java is a statically typed, object-oriented language that runs on the JVM.",

    "It is popular for building enterprise applications and Android apps.",

    "Django is a high-level Python web framework that encourages rapid development and clean design.",

    "Football is a team sport where two sides compete to score goals by moving a ball into the opponent's net.",
]


query = input("\n Ask a question: ")


print("\nINITIAL RETRIEVAL RESULTS")

retrived_documents = documents[:]

for index, document in enumerate(retrived_documents, start=1):
    print(f"\n Document {index}:")
    print(document)


reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


document_pairs = [
    [query, document]
    for document in retrived_documents
]


scores = reranker.predict(document_pairs)


ranked_results = list(zip(retrived_documents, scores))


ranked_results.sort(key=lambda item: item[1], reverse=True)


print("\n =============== RANKED RESULTS ==============")



for index, (document, score) in enumerate(ranked_results, start=1):
    print(f"\n Rank: {index}")
    print("Relevance Score: ", round(float(score), 4))

    print("Document")
    print(document)


