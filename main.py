import os
import streamlit as st
import pandas as pd

import logging


from workflow import process_csv_data, get_workflow_status

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger()

st.set_page_config(
    page_title="🤖 EDA Agent - Análise Inteligente",
    page_icon="🤖",
    layout="wide"
)

if "df" not in st.session_state:
    st.session_state.df = None
    st.session_state.result = None

with st.sidebar:
    st.header("Status do Workflow")
    status = get_workflow_status()
    if status["backend_ready"]:
        st.success("Backend Pronto")
        st.info(f"Modelo: {status['crew_config_status']['model'] if 'model' in status['crew_config_status'] else status['crew_config_status']['current_model']}")
    else:
        st.error("Backend não pronto")
        st.warning("Certifique-se de que o Ollama está rodando (ollama serve)")
    st.markdown("---")

st.header("🤖 EDA Agent - CSV e TXT")




st.subheader("Upload de Arquivo (CSV ou TXT)")
uploaded_file = st.file_uploader("Selecione arquivo", type=['csv', 'txt'])
if uploaded_file:
    if not os.path.exists("data"):
        os.makedirs("data")
        
    file_path = os.path.join("data", uploaded_file.name)
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
        

        
    df = process_csv_data(file_path)
    
    # if df is not None:
    #     st.session_state.df = df
    #     st.session_state.source = f"Arquivo: {uploaded_file.name}"
    #     st.session_state.delim = d
    #     st.session_state.enc = e
    #     st.success("Arquivo carregado com sucesso!")
    # else:
    #     st.error("Não foi possível ler o arquivo")

# if st.session_state.df is not None:
#     st.write(f"Prévia dos dados ({st.session_state.source}):")
#     st.dataframe(st.session_state.df)

#     if st.button("Analisar com IA"):
#         status = get_workflow_status()
#         if status["backend_ready"]:
#             with st.spinner("Analisando dados com agentes..."):
#                 result = process_csv_data(
#                     st.session_state.df,
#                     st.session_state.source,
#                     st.session_state.delim,
#                     st.session_state.enc
#                 )
#             if result["success"]:
#                 st.session_state.result = result
#                 st.rerun()
#             else:
#                 st.error(f"Erro ao analisar os dados: {result['error']}")
#         else:
#             st.warning("Backend não está pronto para processamento")

# if st.session_state.result:
#     st.header("Resultados da Análise")
#     st.markdown(st.session_state.result["result"])
#     with st.expander("Detalhes"):
#         st.json(st.session_state.result["metadata"])

#     if st.button("Limpar Dados"):
#         for key in ("df", "result", "source", "delim", "enc"):
#             if key in st.session_state:
#                 del st.session_state[key]
#         st.rerun()
