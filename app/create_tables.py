from app.core.database import Base, engine
from app.models import Document, DocumentChunk

try:
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

except Exception as error:
    print("Error creating tables:", error)