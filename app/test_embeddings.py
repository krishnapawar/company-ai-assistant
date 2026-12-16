
from app.services.embedding_service import generate_embeddings

texts = [
    "Employees receive 18 paid leaves annually.",
    "Employees can carry forward 5 unused leaves.",
    "Managers must approve leave requests."
]

try:
    embeddings = generate_embeddings(texts)

    print("Total embeddings:", len(embeddings))

    for index, embedding in enumerate(embeddings):
        print(f"Chunk {index}: {len(embedding)} dimensions")

    print("First 5 values:", embeddings[0][:5])

except Exception as error:
    print("Embedding generation failed:", error)
