import os

dockerfile = """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
"""

dockercompose = """version: '3.8'
services:
  app:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - .:/app
    env_file:
      - .env
"""

gitignore = """.env
venv/
.venv/
__pycache__/
*.pyc
data/raw/
data/clean/
models/
.DS_Store
*.log
"""

requirements = """pandas==2.2.2
numpy==1.26.4
scikit-learn==1.5.0
streamlit==1.35.0
plotly==5.22.0
joblib==1.4.2
requests==2.31.0
beautifulsoup4==4.12.3
lxml==5.2.2
python-dotenv==1.0.1
kaggle==1.6.12
tmdbv3api==1.9.0
pytest==8.2.0
"""

open('Dockerfile',         'w', encoding='utf-8').write(dockerfile)
open('docker-compose.yml', 'w', encoding='utf-8').write(dockercompose)
open('.gitignore',         'w', encoding='utf-8').write(gitignore)
open('requirements.txt',   'w', encoding='utf-8').write(requirements)
print('Dockerfile + docker-compose + .gitignore + requirements.txt OK')