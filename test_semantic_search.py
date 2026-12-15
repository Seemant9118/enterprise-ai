import asyncio

from app.services.embedding_services.embedding_service import generate_embeddings, generate_embedding
from app.services.embedding_services.similarity_service import cosine_similarity


documents = [
    "Employees can request leave through the HR portal.",

    "The company provides health insurance to eligible employees.",

    "Staff members can apply for vacation using the employee management system.",

    "Employees must submit their monthly attendance reports.",

    "The organization provides annual performance bonuses."
]


async def main():

    print("Generating document embeddings...")

    document_embeddings = await generate_embeddings(documents)

    query = "How can I apply for holidays?"

    print("\nGenerating query embedding...")

    query_embedding = await generate_embedding(query)

    results = []

    for document, embedding in zip(
        documents,
        document_embeddings
    ):

        score = cosine_similarity(
            query_embedding,
            embedding
        )

        results.append({
            "document": document,
            "similarity": score
        })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    print("\nSearch results:")

    for result in results:

        print({
            "document": result["document"],
            "similarity": round(result["similarity"], 4)
        })


asyncio.run(main())