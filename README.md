\# Assistant IA local (Ollama + Streamlit)



Deux conteneurs orchestrés par Docker Compose : ollama (modèle) et web (interface).



\## Lancer



docker compose up -d --build

docker compose exec ollama ollama pull llama3.2:1b



\## Utiliser



Ouvrir http://localhost:8501

