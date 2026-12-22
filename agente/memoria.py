import os

import psycopg
from fastembed import TextEmbedding
from pgvector.psycopg import register_vector

modelo = TextEmbedding(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",  # entende português
    cache_dir="/opt/modelos",
)


def embed(texto: str):
    return next(iter(modelo.embed([texto])))


db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
db.execute("CREATE EXTENSION IF NOT EXISTS vector")
register_vector(db)
db.execute("""
    CREATE TABLE IF NOT EXISTS memorias (
        id        bigserial PRIMARY KEY,
        agente    text NOT NULL,
        conteudo  text NOT NULL,
        embedding vector(384) NOT NULL,
        criado_em timestamptz NOT NULL DEFAULT now(),
        UNIQUE (agente, conteudo)
    )
""")


def lembrar(agente: str, conteudo: str):
    db.execute(
        "INSERT INTO memorias (agente, conteudo, embedding) VALUES (%s, %s, %s) "
        "ON CONFLICT DO NOTHING",
        (agente, conteudo, embed(conteudo)),
    )


def buscar(agente: str, pergunta: str, k: int = 5, distancia_max: float = 0.8):
    v = embed(pergunta)
    linhas = db.execute(
        "SELECT conteudo, embedding <=> %s AS distancia FROM memorias "
        "WHERE agente = %s ORDER BY distancia LIMIT %s",
        (v, agente, k),
    ).fetchall()
    return [(c, d) for c, d in linhas if d <= distancia_max]


if __name__ == "__main__":
    lembrar("planejador", "O usuário prefere respostas curtas em português.")
    lembrar("planejador", "O deploy do projeto é feito com Docker Compose.")
    for conteudo, d in buscar("planejador", "como subo a aplicação?", distancia_max=2):
        print(f"{d:.3f}  {conteudo}")
