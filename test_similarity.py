from app.services.embedding_services.similarity_service import cosine_similarity


vector_a = [1, 0, 1]
vector_b = [1, 0, 0]
vector_c = [0, 1, 0]

print(cosine_similarity(vector_a, vector_b))
print(cosine_similarity(vector_a, vector_c))