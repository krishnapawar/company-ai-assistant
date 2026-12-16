
from app.core.dependencies import get_db
from app.services.rag_service import ask_question

db_generator = get_db()
db = next(db_generator)

try:
    question = "How many paid leaves does an employee get annually?"

    result = ask_question(
        db=db,
        question=question
    )

    print("\nQUESTION:")
    print(question)

    print("\nAI ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print(source)

finally:
    db_generator.close()
