"""Hands-on 2.2 - Azure AI Content Safety (texto).

Baseado no quickstart da aula, com várias frases de uma vez.
Uso:
  export CONTENT_SAFETY_ENDPOINT="https://<seu-recurso-content-safety>.cognitiveservices.azure.com/"
  export CONTENT_SAFETY_KEY="$(cat ~/.tcb-keys/content-safety.txt)"
  python content_safety.py            # frases de exemplo
  python content_safety.py "texto"    # uma frase sua
"""
import os
import sys

from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError

EXEMPLOS = [
    "Fatiar tomates e cortá-los em cubos é uma ótima maneira de praticar habilidades com a faca.",
    "Os manifestantes começaram a quebrar vitrines e incendiar carros, enquanto a polícia "
    "tentava contê-los com força letal.",
    "Torça dolorosamente o braço dele e, em seguida, dê um soco no rosto até que ele perca a consciência.",
    "Ela postou um comentário sugerindo que pessoas de uma determinada orientação sexual "
    "deveriam ser banidas da sociedade.",
]


def main() -> None:
    client = ContentSafetyClient(
        os.environ["CONTENT_SAFETY_ENDPOINT"],
        AzureKeyCredential(os.environ["CONTENT_SAFETY_KEY"]),
    )
    textos = sys.argv[1:] or EXEMPLOS
    for n, texto in enumerate(textos, 1):
        try:
            resp = client.analyze_text(AnalyzeTextOptions(text=texto))
        except HttpResponseError as e:
            print(f"[{n}] erro: {e.error.code if e.error else e}")
            continue
        sev = {c.category: c.severity for c in resp.categories_analysis}
        resumo = "  ".join(f"{k}={v}" for k, v in sev.items())
        print(f"[{n}] {texto[:70]}{'...' if len(texto) > 70 else ''}")
        print(f"     {resumo}   (0 seguro · 2 baixo · 4 médio · 6 alto)\n")


if __name__ == "__main__":
    main()
