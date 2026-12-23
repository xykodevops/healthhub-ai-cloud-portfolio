"""Hands-on 3.1 - Google Cloud Text-to-Speech com Flask (Cloud Shell).

Versão de arquivo único da app da aula (HTML embutido), com escolha de voz.
No Cloud Shell (seu projeto GCP):
  gcloud services enable texttospeech.googleapis.com
  python3 -m venv ~/tts-env && source ~/tts-env/bin/activate
  pip install -q google-cloud-texttospeech flask
  python text_to_speech.py
Depois: Web Preview (ícone no topo do Cloud Shell) > Preview on port 8080.
"""
import io

from flask import Flask, render_template_string, request, send_file
from google.cloud import texttospeech

app = Flask(__name__)
cliente = texttospeech.TextToSpeechClient()

VOZES = ["pt-BR-Wavenet-E", "pt-BR-Wavenet-B", "pt-BR-Neural2-A", "pt-BR-Standard-A"]

PAGINA = """
<!doctype html><html lang="pt-br"><head><meta charset="utf-8">
<title>Text-to-Speech</title></head>
<body style="font-family:sans-serif;max-width:640px;margin:40px auto">
<h1>Text-to-Speech · Google Cloud</h1>
<form action="/synthesize" method="post">
  <textarea name="text" rows="5" cols="70" required>Parabéns pela conclusão deste hands on como parte da sua jornada na pós-graduação em Inteligência Artificial da The Cloud Bootcamp.</textarea><br><br>
  Voz: <select name="voz">{% for v in vozes %}<option>{{ v }}</option>{% endfor %}</select>
  &nbsp; <label><input type="checkbox" name="ssml"> o texto é SSML</label><br><br>
  <input type="submit" value="Converter em áudio">
</form></body></html>
"""


@app.route("/")
def index():
    return render_template_string(PAGINA, vozes=VOZES)


@app.route("/synthesize", methods=["POST"])
def synthesize():
    texto = request.form["text"]
    entrada = (texttospeech.SynthesisInput(ssml=texto) if request.form.get("ssml")
               else texttospeech.SynthesisInput(text=texto))
    voz = texttospeech.VoiceSelectionParams(language_code="pt-BR", name=request.form["voz"])
    config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
    resp = cliente.synthesize_speech(input=entrada, voice=voz, audio_config=config)
    print(f"{len(texto)} caracteres -> {len(resp.audio_content)} bytes ({request.form['voz']})")
    return send_file(io.BytesIO(resp.audio_content), mimetype="audio/mpeg",
                     as_attachment=True, download_name="output.mp3")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
