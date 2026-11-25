from sqlalchemy import text
from app.database import engine

try:
    with engine.connect() as connection:
        resultado = connection.execute(text("SELECT 1"))
        print("Conexão com Supabase funcionando!")
        print(resultado.scalar())

except Exception as erro:
    print("Erro na conexão:")
    print(erro)