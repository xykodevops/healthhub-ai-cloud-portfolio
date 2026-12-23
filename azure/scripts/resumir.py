"""Hands-on 2.3 - Azure AI Language: sumarização extrativa e abstrativa.

Resolve o desafio da aula: escolher o tipo de resumo ou rodar os dois.
Uso:
  export AZURE_LANGUAGE_ENDPOINT="https://<seu-recurso-language>.cognitiveservices.azure.com/"
  export AZURE_LANGUAGE_KEY="$(cat ~/.tcb-keys/language.txt)"
  python resumir.py documento.txt              # os dois
  python resumir.py documento.txt extrativo
  python resumir.py documento.txt abstrativo
"""
import os
import sys

from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential


def cliente() -> TextAnalyticsClient:
    return TextAnalyticsClient(
        endpoint=os.environ["AZURE_LANGUAGE_ENDPOINT"],
        credential=AzureKeyCredential(os.environ["AZURE_LANGUAGE_KEY"]),
    )


def extrativo(client: TextAnalyticsClient, texto: str, idioma: str) -> None:
    poller = client.begin_extract_summary(
        [{"id": "1", "language": idioma, "text": texto}], max_sentence_count=3
    )
    for r in poller.result():
        if r.is_error:
            print(f"Erro {r.error.code}: {r.error.message}")
            continue
        print("== Resumo extrativo (frases copiadas do original) ==")
        for s in r.sentences:
            print(f"- [{s.rank_score:.2f}] {s.text}")


def abstrativo(client: TextAnalyticsClient, texto: str, idioma: str) -> None:
    poller = client.begin_abstract_summary(
        [{"id": "1", "language": idioma, "text": texto}]
    )
    for r in poller.result():
        if r.is_error:
            print(f"Erro {r.error.code}: {r.error.message}")
            continue
        print("== Resumo abstrativo (texto novo) ==")
        print(" ".join(s.text for s in r.summaries))


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        texto = f.read()
    modo = sys.argv[2] if len(sys.argv) > 2 else "ambos"
    idioma = os.environ.get("IDIOMA", "pt")
    client = cliente()
    if modo in ("extrativo", "ambos"):
        extrativo(client, texto, idioma)
        print()
    if modo in ("abstrativo", "ambos"):
        abstrativo(client, texto, idioma)


if __name__ == "__main__":
    main()
