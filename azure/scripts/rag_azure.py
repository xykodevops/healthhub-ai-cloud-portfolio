"""Hands-on 2.5 (plano B) - RAG com Azure OpenAI + Azure AI Search.

Substitui o "Chat playground > Add your data" da aula, que não existe no Foundry novo.
Mesmo fluxo: PDFs -> trechos -> embeddings (text-embedding-ada-002) -> índice
vetorial no AI Search (Free) -> busca híbrida -> resposta do gpt-4.1-mini citando a fonte.

Uso:
  source ~/tcb-venv/bin/activate
  pip install -q openai azure-search-documents pypdf
  export AZURE_OPENAI_ENDPOINT="https://<seu-recurso-openai>.openai.azure.com/"
  export AZURE_OPENAI_KEY="$(cat ~/.tcb-keys/azure-openai.txt)"
  export AZURE_SEARCH_ENDPOINT="https://<seu-servico-search>.search.windows.net"
  export AZURE_SEARCH_KEY="$(cat ~/.tcb-keys/azure-search.txt)"
  python rag_azure.py indexar ../material/openai
  python rag_azure.py perguntar "Como posso agendar uma consulta médica?"
  python rag_azure.py perguntas      # roda as perguntas da aula
"""
import os
import sys
from pathlib import Path

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    HnswAlgorithmConfiguration,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SimpleField,
    VectorSearch,
    VectorSearchProfile,
)
from azure.search.documents.models import VectorizedQuery
from openai import AzureOpenAI
from pypdf import PdfReader

INDICE = "tcb-openai-index"
MODELO_EMB = "text-embedding-ada-002"   # nome do deployment
MODELO_CHAT = "gpt-4.1-mini"            # nome do deployment
DIM = 1536                              # dimensão do ada-002
API_VERSION = "2024-10-21"

PERGUNTAS_AULA = [
    "Como posso agendar uma consulta médica?",
    "Posso agendar uma consulta para outra pessoa?",
    "Qual o planejamento de aulas online?",
    "Como a inteligência artificial é usada na educação?",
    "Quais as normas e regulamentos globais?",
    "O que é gestão de identidades e acessos (IAM)?",
    "Qual a capital da Austrália?",   # fora dos documentos: deve dizer que não sabe
]


def env(nome: str) -> str:
    valor = os.environ.get(nome)
    if not valor:
        sys.exit(f"Falta a variável {nome} (veja o cabeçalho do script).")
    return valor


def aoai() -> AzureOpenAI:
    return AzureOpenAI(azure_endpoint=env("AZURE_OPENAI_ENDPOINT"),
                       api_key=env("AZURE_OPENAI_KEY"), api_version=API_VERSION)


def cred_search() -> AzureKeyCredential:
    return AzureKeyCredential(env("AZURE_SEARCH_KEY"))


def trechos_do_pdf(caminho: Path, tamanho: int = 800, sobra: int = 150):
    texto = "\n".join((p.extract_text() or "") for p in PdfReader(caminho).pages)
    texto = " ".join(texto.split())
    inicio = 0
    while inicio < len(texto):
        yield texto[inicio:inicio + tamanho]
        inicio += tamanho - sobra


def criar_indice() -> None:
    campos = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SimpleField(name="arquivo", type=SearchFieldDataType.String, filterable=True),
        SearchableField(name="trecho", type=SearchFieldDataType.String, analyzer_name="pt-Br.microsoft"),
        SearchField(name="vetor", type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                    searchable=True, vector_search_dimensions=DIM,
                    vector_search_profile_name="perfil-hnsw"),
    ]
    busca_vetorial = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="hnsw")],
        profiles=[VectorSearchProfile(name="perfil-hnsw", algorithm_configuration_name="hnsw")],
    )
    cliente = SearchIndexClient(env("AZURE_SEARCH_ENDPOINT"), cred_search())
    cliente.create_or_update_index(SearchIndex(name=INDICE, fields=campos, vector_search=busca_vetorial))
    print(f"Índice '{INDICE}' pronto.")


def indexar(pasta: str) -> None:
    criar_indice()
    oa = aoai()
    docs = []
    for pdf in sorted(Path(pasta).glob("*.pdf")):
        partes = list(trechos_do_pdf(pdf))
        vetores = oa.embeddings.create(model=MODELO_EMB, input=partes).data
        for i, (parte, v) in enumerate(zip(partes, vetores)):
            docs.append({"id": f"{pdf.stem}-{i}", "arquivo": pdf.name,
                         "trecho": parte, "vetor": v.embedding})
        print(f"- {pdf.name}: {len(partes)} trecho(s)")
    sc = SearchClient(env("AZURE_SEARCH_ENDPOINT"), INDICE, cred_search())
    res = sc.upload_documents(docs)
    print(f"Enviados {sum(r.succeeded for r in res)}/{len(docs)} trechos ao AI Search.")


def buscar(pergunta: str, oa: AzureOpenAI, k: int = 3):
    vetor = oa.embeddings.create(model=MODELO_EMB, input=[pergunta]).data[0].embedding
    sc = SearchClient(env("AZURE_SEARCH_ENDPOINT"), INDICE, cred_search())
    consulta = VectorizedQuery(vector=vetor, k_nearest_neighbors=k, fields="vetor")
    return list(sc.search(search_text=pergunta, vector_queries=[consulta],   # híbrida
                          select=["arquivo", "trecho"], top=k))


def perguntar(pergunta: str, oa: AzureOpenAI | None = None) -> None:
    oa = oa or aoai()
    achados = buscar(pergunta, oa)
    contexto = "\n\n".join(f"[{d['arquivo']}] {d['trecho']}" for d in achados)
    resp = oa.chat.completions.create(
        model=MODELO_CHAT, temperature=0.2, max_tokens=400,
        messages=[
            {"role": "system", "content":
                "Responda em português do Brasil usando SOMENTE o contexto fornecido. "
                "Cite entre colchetes o arquivo de onde tirou cada informação. "
                "Se a resposta não estiver no contexto, diga que não encontrou nos documentos."},
            {"role": "user", "content": f"Contexto:\n{contexto}\n\nPergunta: {pergunta}"},
        ],
    )
    fontes = ", ".join(sorted({d["arquivo"] for d in achados}))
    uso = resp.usage
    print(f"\n### {pergunta}\n{resp.choices[0].message.content}")
    print(f"(fontes buscadas: {fontes} | tokens: {uso.prompt_tokens}+{uso.completion_tokens})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "indexar" and len(sys.argv) == 3:
        indexar(sys.argv[2])
    elif cmd == "perguntar" and len(sys.argv) == 3:
        perguntar(sys.argv[2])
    elif cmd == "perguntas":
        cliente = aoai()
        for p in PERGUNTAS_AULA:
            perguntar(p, cliente)
    else:
        sys.exit(__doc__)
