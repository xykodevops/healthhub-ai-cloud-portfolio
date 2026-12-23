"""Hands-on 3.2 - Google Cloud Speech-to-Text (API v2, modelo long) a partir do bucket.

Mesma configuração da transcrição feita no console, mais um teste de adaptação:
"dicas" de frases para corrigir nomes próprios ("The Cloud Bootcamp", "hands on").

No Cloud Shell (seu projeto GCP), com o venv do 3.1:
  source ~/tts-env/bin/activate && pip install -q google-cloud-speech
  python speech_to_text.py                # sem dicas
  python speech_to_text.py --dicas        # com adaptação de frases
"""
import sys

import google.auth
from google.cloud.speech_v2 import SpeechClient
from google.cloud.speech_v2.types import cloud_speech as cs

ARQUIVO = "gs://<seu-bucket>/output.mp3"
DICAS = ["The Cloud Bootcamp", "hands on", "pós-graduação em Inteligência Artificial"]


def main() -> None:
    _, projeto = google.auth.default()
    adaptacao = None
    if "--dicas" in sys.argv:
        frases = [cs.PhraseSet.Phrase(value=d, boost=15) for d in DICAS]
        adaptacao = cs.SpeechAdaptation(phrase_sets=[
            cs.SpeechAdaptation.AdaptationPhraseSet(inline_phrase_set=cs.PhraseSet(phrases=frases))
        ])
    config = cs.RecognitionConfig(
        auto_decoding_config=cs.AutoDetectDecodingConfig(),
        language_codes=["pt-BR"],
        model="long",
        adaptation=adaptacao,
        features=cs.RecognitionFeatures(enable_word_confidence=True),
    )
    pedido = cs.BatchRecognizeRequest(
        recognizer=f"projects/{projeto}/locations/global/recognizers/_",
        config=config,
        files=[cs.BatchRecognizeFileMetadata(uri=ARQUIVO)],
        recognition_output_config=cs.RecognitionOutputConfig(
            inline_response_config=cs.InlineOutputConfig()),
    )
    print(f"Transcrevendo {ARQUIVO} ({'com' if adaptacao else 'sem'} dicas)...")
    resposta = SpeechClient().batch_recognize(request=pedido).result(timeout=180)
    for r in resposta.results[ARQUIVO].transcript.results:
        alt = r.alternatives[0]
        print(f"[{alt.confidence:.2f}] {alt.transcript}")
        baixas = [f"{w.word}({w.confidence:.2f})" for w in alt.words if w.confidence < 0.7]
        if baixas:
            print("  palavras com baixa confiança:", ", ".join(baixas))


if __name__ == "__main__":
    main()
