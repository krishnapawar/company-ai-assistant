import re

def create_chunks(
    text,
    document_id,
    filename, 
    chunk_size=1000,
    overlap=150
    ):

    if chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")
    
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be a non-negative integer less than chunk_size")

    # Split the text into sentences using regex

    text = re.sub(r'\s+', ' ', text).strip()  # Normalize whitespace

    if not text:
        return []
    
    chunks = []
    chunk_id =0
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start+chunk_size, text_len)

        if end < text_len:
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary
            
        chunk_text = text[start:end].strip()

        if chunk_text:
            chunks.append({
                "document_id": document_id,
                "chunk_id": chunk_id,
                "filename": filename,
                "content": chunk_text
            })

            chunk_id += 1
        
        if end>= text_len:
            break
        
        # Move forward while retaining overlap
        start = max(0, end - overlap)

    return chunks


