retrived_results = [1, 0, 1, 0, 0]

total_relevant = 3


relevant_retrieved = sum(retrived_results)

total_retrieved = len(retrived_results)


contxt_precision = (relevant_retrieved / total_retrieved)

context_recall = (relevant_retrieved / total_relevant)


print(" ============= RETRIEVAL EVALUATION ================= ")

print("total retrieved: ", total_retrieved)

print("Relevant retrieved: ", relevant_retrieved)

print("Context precision: ", round(contxt_precision * 100, 2), "%")
print("Context recall: ", round(context_recall * 100, 2), "%")