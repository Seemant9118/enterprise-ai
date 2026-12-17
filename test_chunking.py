from app.services.documents.chunking_service import (
    count_tokens,
    split_text_into_chunks,
)


sample_text = """
Employees are entitled to annual leave according to company policy.
All leave requests must be submitted through the HR portal.

The reporting manager is responsible for reviewing and approving
employee leave requests.

Employees should submit leave requests in advance whenever possible.
Emergency leave may follow a separate approval process.

The company also provides health insurance to eligible employees.
Employees can contact HR for insurance-related questions.
""" * 30


chunks = split_text_into_chunks(
    text=sample_text,
    chunk_size=100,
    overlap=20,
)

print(f"Total chunks: {len(chunks)}")

for index, chunk in enumerate(chunks):
    token_count = count_tokens(chunk)

    print(f"\nChunk {index + 1}")
    print(f"Token count: {token_count}")
    print(chunk[:150])
