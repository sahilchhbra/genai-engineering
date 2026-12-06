evalutaion_results = {

    "context_precision": 0.90,
    "context_recall": 0.45,
    "faithfulness": 0.95,
    "answer_relevancy": 0.90
}


print("============= RAG Evaluation Results ==============")

for metric, score in evalutaion_results.items():
    print(f" {metric}: {score:.2f}")


print("\n=============== Performance Analysis ======================")

if evalutaion_results["context_precision"] < 0.7:
    print("Issue: too much irrelevant retrieved context")

if evalutaion_results["context_recall"] < 0.7:
    print("Issue: Important info must be missing")

if evalutaion_results["faithfulness"] < 0.7:
    print("Issue: generated answer must contain unsupported claims")

if evalutaion_results["answer_relevancy"] < 0.7:
    print("Issue: generated answer may not address the question properly.")