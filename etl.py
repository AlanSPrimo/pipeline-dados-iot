import pandas as pd
from sqlalchemy import create_engine, text

# Conexão com o banco de dados
# Formato: postgresql://usuario:senha@host:porta/nome_do_banco
engine = create_engine('postgresql://user:password@localhost:5432/database')

def run_improved_etl():
    print("📥 Iniciando Extração...")
    # Lendo o CSV extraído do Kaggle
    df = pd.read_csv('temperatures.csv')

    # 1. Renomeação de Colunas para facilitar o uso no banco e no Dashboard
    df = df.rename(columns={
        'noted_date': 'timestamp',
        'temp': 'temperatura',
        'id': 'leitura_id',
        'out/in': 'ambiente'
    })

    # 2. Tratamento de Dados (Conversão)
    print("⚙️ Processando e tratando os dados...")
    # Convertendo data indicando o formato correto (Dia-Mês-Ano) para evitar erros
    df['timestamp'] = pd.to_datetime(df['timestamp'], format='%d-%m-%Y %H:%M')
    # Garantindo que a coluna temperatura seja tratada como número
    df['temperatura'] = pd.to_numeric(df['temperatura'], errors='coerce')

    # 3. Limpeza (Remover Nulos e Duplicatas)
    antes = len(df)
    df = df.dropna(subset=['temperatura', 'timestamp']) # Remove se não tiver temperatura ou data válida
    df = df.drop_duplicates(subset=['timestamp', 'temperatura']) # Remove registros exatamente idênticos
    print(f"🧹 Limpeza concluída: {antes - len(df)} linhas removidas.")

    # 4. Forçar exclusão da tabela antiga e de Views dependentes
    print("🗑️ Limpando dependências antigas no banco...")
    with engine.connect() as conn:
        # O CASCADE destrói a tabela e as views que dependem dela para evitar erros no if_exists='replace'
        conn.execute(text("DROP TABLE IF EXISTS temperature_readings CASCADE;"))
        conn.commit()

    # 5. Carga no Banco
    print("🚀 Carregando dados no PostgreSQL...")
    df.to_sql('temperature_readings', engine, if_exists='replace', index=False)

    # 6. Automação das Views (Lógica de Negócio direto no Banco)
    print("📊 Criando Views SQL...")
    with engine.connect() as conn:
        # View 1: Média de temperatura por ambiente (Interno/Externo)
        conn.execute(text("""
            CREATE OR REPLACE VIEW view_media_dispositivo AS
            SELECT ambiente, ROUND(AVG(temperatura)::numeric, 2) as media_temp
            FROM temperature_readings
            GROUP BY ambiente;
        """))
        
        # View 2: Temperaturas máximas e mínimas por dia
        conn.execute(text("""
            CREATE OR REPLACE VIEW view_evolucao_diaria AS
            SELECT DATE(timestamp) as data, 
                   MAX(temperatura) as temp_max, 
                   MIN(temperatura) as temp_min
            FROM temperature_readings
            GROUP BY DATE(timestamp)
            ORDER BY data;
        """))
        # Confirma as transações da criação das views
        conn.commit()
        
    print("✅ ETL e Views finalizados com sucesso!")

if __name__ == "__main__":
    run_improved_etl()
