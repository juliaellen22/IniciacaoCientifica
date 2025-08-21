import streamlit as st
import fitz
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    st.error("Chave da API do Gemini não encontrada. Defina a variável GEMINI_API_KEY.")
else:
    genai.configure(api_key=api_key)

# --- Funções ---
def extract_text_from_pdf(file_bytes):
    """Extrai texto de um PDF a partir dos bytes."""
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        text = ""
        for page in doc:
            page_text = page.get_text()
            if page_text.strip():
                text += page_text
        return text.strip()

def split_into_subjects(text):
    """Divide o texto em blocos por parágrafo."""
    return [subject.strip() for subject in text.split('\n\n') if subject.strip()]

def analyze_with_llm(subjects_aluno, subjects_opcionais):
    """Compara matérias do aluno com todas as matérias do outro pdf usando Gemini."""
    prompt = f"""
Compare as seguintes matérias do Aluno com as Matérias.
Não é necessário precisão extrema, dê apenas com base no que você sabe.
Identifique as matérias do Aluno que tenham 50% ou mais de similaridade com alguma matéria opcional.

Matérias do Aluno:
{chr(10).join(subjects_aluno)}

Matérias Opcionais:
{chr(10).join(subjects_opcionais)}

Responda apenas com uma lista das matérias do Aluno que podem ser excluídas.
"""
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Erro ao consultar a IA: {e}"

# --- Configuração do Streamlit ---
st.set_page_config(page_title="Análise de Matérias com IA", layout="wide")
st.title("Análise de Matérias que Podem Ser Excluídas")

# Uploads
col1, col2 = st.columns(2)
with col1:
    pdf1_file = st.file_uploader("Upload do PDF do Aluno", type=["pdf"])
with col2:
    pdf2_file = st.file_uploader("Upload do PDF de Matérias Opcionais", type=["pdf"])

st.markdown("---")

# Botão de execução
if st.button("Executar Análise com IA"):
    if pdf1_file and pdf2_file:
        with st.spinner("Processando... Analisando com IA."):
            # Extrair textos
            text_aluno = extract_text_from_pdf(pdf1_file.getvalue())
            text_opcional = extract_text_from_pdf(pdf2_file.getvalue())

            if not text_aluno or not text_opcional:
                st.error("Um ou ambos os PDFs não possuem texto extraível.")
            else:
                subjects_aluno = split_into_subjects(text_aluno)
                subjects_opcionais = split_into_subjects(text_opcional)

                resultado_llm = analyze_with_llm(subjects_aluno, subjects_opcionais)

                st.subheader("Matérias do Aluno que Podem Ser Excluídas")
                if resultado_llm and resultado_llm.lower() != "nenhuma matéria a ser excluída.":
                    st.write(resultado_llm)
                else:
                    st.info("Nenhuma matéria a ser excluída.")
    else:
        st.error("Por favor, faça o upload dos dois arquivos PDF.")
