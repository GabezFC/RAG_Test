FROM python:3.12-slim
WORKDIR /app
# Claude Code (instalador oficial)
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && curl -fsSL https://claude.ai/install.sh | bash \
    && ln -s /root/.local/bin/claude /usr/local/bin/claude \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Baixa o modelo no build: o container roda com read_only
RUN python -c "from fastembed import TextEmbedding; TextEmbedding('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', cache_dir='/opt/modelos')"
# O Claude Code precisa de pasta gravável; só /tmp é
ENV HF_HOME=/tmp/hf HOME=/tmp CLAUDE_CONFIG_DIR=/tmp/claude DISABLE_AUTOUPDATER=1
COPY agente/memoria.py agente/agente.py ./
