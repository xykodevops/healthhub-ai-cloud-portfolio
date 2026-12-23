"""Hands-on 2.3 - Azure AI Language pelo SDK (substitui o Language Studio).

O Language Studio recusou o login de conta pessoal (tenant 'Microsoft Services'),
então os mesmos testes da aula são feitos aqui, com a chave do recurso.

Uso:
  source ~/tcb-venv/bin/activate
  pip install -q azure-ai-textanalytics azure-ai-language-conversations
  export AZURE_LANGUAGE_ENDPOINT="https://<seu-recurso-language>.cognitiveservices.azure.com/"
  export AZURE_LANGUAGE_KEY="$(cat ~/.tcb-keys/language.txt)"
  python linguagem.py pii        # dados pessoais (texto fictício)
  python linguagem.py idioma     # detecção de idioma
  python linguagem.py conversa   # resumo de conversa (recap, issue, resolution)
"""
import os
import sys

from azure.ai.language.conversations import ConversationAnalysisClient
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

ENDPOINT = os.environ.get("AZURE_LANGUAGE_ENDPOINT", "")
CRED = AzureKeyCredential(os.environ.get("AZURE_LANGUAGE_KEY", ""))

TEXTO_PII = (
    "Meu nome é Carlos Andrade, CPF 123.456.789-09, moro na Rua das Flores, 100, "
    "Curitiba. Meu e-mail é carlos.andrade@exemplo.com e meu telefone é (41) 99999-0000."
)

TEXTOS_IDIOMA = [
    "A consulta foi remarcada para amanhã às 14 horas.",
    "The appointment was moved to tomorrow at 2 PM.",
    "La cita se cambió para mañana a las 14 horas.",
    "Painfully twist his arm jusqu'à ce qu'il perde connaissance.",
]

CONVERSA = [
    ("Agent", "Olá, você está conversando com Rene. Como posso ajudar?"),
    ("Customer", "Oi, eu tentei configurar a conexão wifi para a máquina de espresso "
                 "Smart Brew 300, mas não funcionou."),
    ("Agent", "Sinto muito por ouvir isso. Você poderia pressionar o botão de conexão wifi, "
              "segurar por 3 segundos, e me informar se a luz de energia está piscando lentamente?"),
    ("Customer", "Sim, eu pressionei o botão de conexão wifi, e agora a luz de energia está "
                 "piscando lentamente."),
    ("Agent", "Ótimo. Agora, por favor, verifique no seu aplicativo Contoso Coffee. "
              "Ele solicita que você conecte com a máquina?"),
    ("Customer", "Não. Nada aconteceu."),
    ("Agent", "Sinto muito por isso. Deixe-me ver se há outra maneira de resolver o problema. "
              "Por favor, aguarde um minuto."),
]


def pii() -> None:
    client = TextAnalyticsClient(ENDPOINT, CRED)
    r = client.recognize_pii_entities([TEXTO_PII], language="pt")[0]
    if r.is_error:
        sys.exit(f"Erro {r.error.code}: {r.error.message}")
    print("Original :", TEXTO_PII)
    print("Mascarado:", r.redacted_text, "\n")
    for e in r.entities:
        print(f"- {e.category:<22} {e.text:<32} confiança {e.confidence_score:.2f}")


def idioma() -> None:
    client = TextAnalyticsClient(ENDPOINT, CRED)
    for texto, r in zip(TEXTOS_IDIOMA, client.detect_language(TEXTOS_IDIOMA)):
        if r.is_error:
            print(f"Erro {r.error.code}: {r.error.message}")
            continue
        p = r.primary_language
        print(f"{p.iso6391_name:<3} {p.name:<12} {p.confidence_score:.2f}  | {texto}")


def conversa() -> None:
    client = ConversationAnalysisClient(ENDPOINT, CRED)
    itens = [
        {"id": str(i), "participantId": papel, "role": papel, "text": texto}
        for i, (papel, texto) in enumerate(CONVERSA, 1)
    ]
    poller = client.begin_conversation_analysis(
        task={
            "displayName": "tcb-resumo-conversa",
            "analysisInput": {
                "conversations": [{
                    "id": "1", "language": "pt", "modality": "text",
                    "conversationItems": itens,
                }]
            },
            "tasks": [{
                "taskName": "resumo",
                "kind": "ConversationalSummarizationTask",
                "parameters": {"summaryAspects": ["recap", "issue", "resolution"]},
            }],
        }
    )
    resultado = poller.result()
    tarefa = resultado["tasks"]["items"][0]
    if tarefa.get("status") != "succeeded":
        sys.exit(f"Tarefa: {tarefa.get('status')} {tarefa.get('error', '')}")
    for c in tarefa["results"]["conversations"]:
        for s in c["summaries"]:
            print(f"== {s['aspect']} ==\n{s['text']}\n")
    for erro in tarefa["results"].get("errors", []):
        print("Erro:", erro)


if __name__ == "__main__":
    acoes = {"pii": pii, "idioma": idioma, "conversa": conversa}
    if len(sys.argv) != 2 or sys.argv[1] not in acoes:
        sys.exit(__doc__)
    acoes[sys.argv[1]]()
