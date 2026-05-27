import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import plotly.io as pio

# --- CONFIGURAÇÃO INICIAL ---
st.set_page_config(page_title="Dashboard IoT", layout="wide")
pio.templates.default = "plotly_white" # Tema limpo para os gráficos

# Conexão com o banco de dados
engine = create_engine('postgresql://user:password@localhost:5432/database')

@st.cache_data
def executar_query(query):
    """Função genérica para rodar queries e retornar um DataFrame Pandas"""
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

# --- CABEÇALHO ---
st.title('🌡️ Painel Completo de Monitoramento IoT')
st.markdown("Visão 360º de dispositivos, horários e variações de temperatura.")
st.markdown("---")

try:
    # --- 1. CARTÕES DE MÉTRICAS (KPIs) ---
    df_metrics = executar_query("""
        SELECT 
            ROUND(AVG(temperatura)::numeric, 1) as media,
            MAX(temperatura) as maxima,
            MIN(temperatura) as minima,
            COUNT(*) as total_leituras
        FROM temperature_readings
    """)
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Média Geral", f"{df_metrics['media'][0]} °C")
    m2.metric("Pico Máximo", f"{df_metrics['maxima'][0]} °C", delta_color="normal")
    m3.metric("Pico Mínimo", f"{df_metrics['minima'][0]} °C", delta_color="normal")
    m4.metric("Total de Leituras", f"{df_metrics['total_leituras'][0]:,}".replace(",", "."))
    
    st.markdown("---")

    # --- 2. GRÁFICOS: DISPOSITIVOS E HORÁRIOS ---
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Média de Temperatura por Dispositivo")
        # Usamos a coluna 'ambiente' (In/Out) que mapeamos do Kaggle como nosso "dispositivo/sensor"
        df_dispositivos = executar_query("""
            SELECT ambiente as device_id, ROUND(AVG(temperatura)::numeric, 2) as avg_temp 
            FROM temperature_readings 
            GROUP BY ambiente
        """)
        
        fig1 = px.bar(
            df_dispositivos, 
            x='device_id', 
            y='avg_temp',
            text='avg_temp',
            color='device_id',
            color_discrete_sequence=px.colors.qualitative.Pastel,
            labels={'device_id': 'Dispositivo / Sensor', 'avg_temp': 'Temperatura Média (°C)'}
        )
        fig1.update_traces(texttemplate='%{text:.1f}°C', textposition='outside')
        fig1.update_layout(showlegend=False)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Volume de Leituras por Hora do Dia")
        df_hora = executar_query("""
            SELECT EXTRACT(HOUR FROM timestamp) as hora, COUNT(*) as contagem 
            FROM temperature_readings 
            GROUP BY EXTRACT(HOUR FROM timestamp) 
            ORDER BY hora
        """)
        
        fig2 = px.area(
            df_hora, 
            x='hora', 
            y='contagem',
            markers=True,
            color_discrete_sequence=['#00D2B4'],
            labels={'hora': 'Hora do Dia (0-23h)', 'contagem': 'Qtd. de Leituras'}
        )
        # Força o eixo X a mostrar todas as horas redondinhas
        fig2.update_xaxes(dtick=1) 
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # --- 3. GRÁFICO: EVOLUÇÃO DIÁRIA (MÁX/MÍN) ---
    st.subheader("Temperaturas Máximas e Mínimas por Dia")
    df_max_min = executar_query("""
        SELECT DATE(timestamp) as data, MAX(temperatura) as temp_max, MIN(temperatura) as temp_min 
        FROM temperature_readings 
        GROUP BY DATE(timestamp) 
        ORDER BY data
    """)
    
    # Ajustando os dados para o Plotly ler as duas linhas facilmente
    df_long = df_max_min.melt(id_vars=['data'], value_vars=['temp_max', 'temp_min'], 
                              var_name='Métrica', value_name='Temperatura')
    df_long['Métrica'] = df_long['Métrica'].map({'temp_max': 'Temp. Máxima', 'temp_min': 'Temp. Mínima'})

    fig3 = px.line(
        df_long, 
        x='data', 
        y='Temperatura',
        color='Métrica',
        markers=True,
        color_discrete_sequence=['#FF6B6B', '#4D96FF'], # Vermelho para Máx, Azul para Mín
        labels={'data': 'Data da Leitura', 'Temperatura': 'Temperatura (°C)'}
    )
    
    # Posiciona a legenda dentro do gráfico para economizar espaço e ficar mais elegante
    fig3.update_layout(legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01, title=""))
    st.plotly_chart(fig3, use_container_width=True)

except Exception as e:
    st.error(f"Erro ao conectar com o banco de dados ou processar as views. Certifique-se de que o Docker está rodando e o ETL foi executado. Erro técnico: {e}")
