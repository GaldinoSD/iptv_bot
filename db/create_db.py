import os
import sys

# Garante que o Python reconheça a pasta principal do projeto
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.session import engine
from db import models

print("📦 Criando tabelas no banco de dados...")
models.Base.metadata.create_all(bind=engine)
print("✅ Banco de dados inicializado com sucesso!")
