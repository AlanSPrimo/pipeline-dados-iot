# Pipeline de Dados IoT: Monitoramento Térmico

Este projeto implementa uma arquitetura completa (*end-to-end*) de Engenharia de Dados para ingestão, tratamento, armazenamento e visualização de métricas de temperatura coletadas por sensores IoT em ambientes internos e externos.

---

## Stack Tecnológica

| Componente | Ferramenta | Propósito |
| :--- | :--- | :--- |
| **Linguagem Base** | Python 3 | Orquestração, extração e transformação de dados. |
| **Infraestrutura** | Docker & Compose | Isolamento do ambiente e persistência de volumes. |
| **Banco de Dados** | PostgreSQL 16 | Armazenamento seguro e processamento de *Views* SQL. |
| **Manipulação** | Pandas & SQLAlchemy | Higienização de dados e conexão com o banco. |
| **Front-end** | Streamlit & Plotly | Criação do Dashboard analítico interativo. |

---

## Passo a Passo para Execução (Como rodar do zero)

Siga os passos abaixo para executar este projeto localmente na sua máquina Linux/Ubuntu.

### 1. Pré-requisitos
Certifique-se de ter instalado em sua máquina:
* Git
* Python 3
* Docker e Docker Compose

### 2. Clonar o Repositório
Abra o seu terminal e faça o clone deste projeto para a sua máquina:
```bash
git clone [https://github.com/AlanSPrimo/pipeline-dados-iot.git](https://github.com/AlanSPrimo/pipeline-dados-iot.git)
cd pipeline-dados-iot
