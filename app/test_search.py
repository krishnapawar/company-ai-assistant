
from app.core.dependencies import get_db
from app.services.search_service import semantic_search

db_generator = get_db()
db = next(db_generator)

try:
    question = "How many paid leaves are available?"

    results = semantic_search(
        db=db,
        question=question,
        limit=5
    )

    for result in results:
        print("\nSimilarity:", result["similarity"])
        print("Content:", result["content"])

finally:
    db_generator.close()
