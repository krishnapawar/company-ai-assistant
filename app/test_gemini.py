
from app.services.gemini_service import generate_answer

try:
    question = "Explain RAG in simple Hinglish with an example."

    answer = generate_answer(question)

    print("\nGemini Answer:\n")
    print(answer)

except Exception as error:
    print("Gemini API failed:", error)
