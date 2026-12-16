from sqlalchemy import text
from app.core.dependencies import get_db

db_generator = get_db()
db = next(db_generator)

try:
    result = db.execute(text("SELECT 1"))
    print("Database session working:", result.scalar())

finally:
    db_generator.close()
    print("Database session closed successfully!")