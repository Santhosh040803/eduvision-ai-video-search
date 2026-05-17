
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        python3-setuptools \
        python3-pip \
        ffmpeg \
        git \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip, setuptools, wheel
RUN python3 -m pip install --upgrade pip setuptools wheel

RUN pip install git+https://github.com/openai/whisper.git

# Install Python dependencies directly (no requirements.txt)
RUN pip install --no-cache-dir --prefer-binary \
        # openai-whisper==20230314 \
        sentence-transformers==2.7.0 \ 
        chromadb==0.5.0 \
        sqlalchemy==2.0.30 \
        psycopg2-binary==2.9.9 \
        python-dotenv==1.0.1 \
        torch==2.2.0 \
        numpy==1.25.2\
        tqdm==4.66.4

# Copy ingestion code
COPY . .

# Optional: default entrypoint
ENTRYPOINT ["python3", "ingest.py"]










# FROM python:3.10-slim

# # Install build dependencies
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     ffmpeg \
#     curl \
#     build-essential \
#     python3-dev \
#     libsndfile1 \
#     pkg-config \
#     git \
#     && rm -rf /var/lib/apt/lists/*

# WORKDIR /app

# COPY requirements.txt .

# RUN pip install --upgrade pip setuptools wheel
# RUN pip install --no-cache-dir -r requirements.txt

# COPY . .

# CMD ["python", "ingest.py"]












# FROM python:3.11-slim

# # Install system dependencies for FFmpeg, audio processing, and builds
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     ffmpeg \
#     curl \
#     build-essential \
#     python3-dev \
#     libsndfile1 \
#     pkg-config \
#     && rm -rf /var/lib/apt/lists/*

# # Upgrade pip, setuptools, wheel
# RUN pip install --upgrade pip setuptools wheel

# WORKDIR /app

# # Copy requirements and install Python dependencies
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# # Pre-download Whisper base model weights
# RUN python -c "import whisper; whisper.load_model('base')"

# # Pre-download embedding model
# RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# # Copy the ingestion scripts
# COPY . .

# # Default entrypoint
# ENTRYPOINT ["python", "ingest.py"]













# FROM python:3.11-slim

# RUN apt-get update && apt-get install -y --no-install-recommends \
#     ffmpeg \
#     curl \
#     && rm -rf /var/lib/apt/lists/*

# WORKDIR /app

# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# # Pre-download Whisper base model weights
# RUN python -c "import whisper; whisper.load_model('base')"

# # Pre-download embedding model
# RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# COPY . .

# ENTRYPOINT ["python", "ingest.py"]
