from flask import Flask, jsonify, send_file
import pandas as pd
import os
import pygame

# Criação da aplicação Flask
app = Flask(__name__)
pygame.mixer.init()
tocar = []
tocado = []
tocando = False
musicas = pd.DataFrame(columns=["uuid", "titulo", "autor", "duracao"])

#
# BASE E IMPORTS #########################################################
# ROTAS DO FLASK #########################################################
#


@app.route('/status')
def status():
    return jsonify({"mensagem": "Servidor Flask ativo!"})


@app.route('/musicas')
def get_musicas_root():
    return jsonify(musicas.to_dict(orient="records"))


@app.route('/to_playlist/<uuid>', methods=['POST'])
def to_playlist(uuid):
    if uuid in musicas["uuid"].values:
        tocar.append(uuid)
        return jsonify({"status": "feito"}), 200
    return jsonify({"status": "erro"}), 404


@app.route('/get_playlist', methods=['GET'])
def get_playlist():
    playlist_dados = [
        musicas.loc[musicas["uuid"] == uuid].to_dict(orient="records")[0]
        for uuid in tocar
        if uuid in musicas["uuid"].values
    ]
    return jsonify(playlist_dados)


@app.route('/proxima')
def proxima():
    if not tocar:
        return jsonify({"erro": "Playlist vazia"}), 400
    try:
        tocado.append(tocar.pop(0))
        tocar_musica(tocar[0])
        return jsonify({"status": "feito"}), 200
    except Exception:
        return jsonify({"status": "erro"}), 404


@app.route('/anterior')
def anterior():
    if not tocado:
        return jsonify({"erro": "Nenhuma música anterior"}), 400
    try:
        tocar.insert(0, tocado.pop())
        tocar_musica(tocar[0])
        return jsonify({"status": "feito"}), 200
    except Exception:
        return jsonify({"status": "erro"}), 404


@app.route('/play/<uuid>')
def tocar_musica_rota(uuid):
    if len(tocar) > 0:
        tocado.append(tocar.pop(0))
    if uuid not in musicas["uuid"].values:
        return jsonify({"erro": "UUID inválido"}), 404
    tocar.insert(0, uuid)
    return tocar_musica(tocar[0])


@app.route('/imagem/<uuid>')
def get_imagem(uuid):
    pasta_img = "img"
    if not os.path.exists(pasta_img):
        return jsonify({"erro": "Pasta de imagens não encontrada."}), 500

    # Extensões suportadas (pode ampliar conforme necessidade)
    extensoes = [".png", ".jpg", ".jpeg", ".gif", ".webp"]

    # Tenta encontrar o arquivo com qualquer extensão válida
    for ext in extensoes:
        caminho = os.path.join(pasta_img, f"{uuid}{ext}")
        if os.path.isfile(caminho):
            mimetype = f"image/{ext.lstrip('.')}"
            return send_file(caminho, mimetype=mimetype)

    # Caso nenhuma imagem específica seja encontrada
    caminho_padrao = os.path.join(pasta_img, "padrao.png")
    if os.path.isfile(caminho_padrao):
        return send_file(caminho_padrao, mimetype="image/png")

    # Caso nem a imagem padrão exista
    return jsonify({
        "erro": f"Imagem '{uuid}' não encontrada e padrão ausente."
    }), 404


def tocar_musica(uuid):
    caminho = f"mp3/{uuid}.mp3"
    if os.path.exists(caminho):
        pygame.mixer.music.load(f"mp3/{uuid}.mp3")
        pygame.mixer.music.play()
        print(
            f"Tocando: {
                musicas.loc[musicas['uuid'] == uuid, 'titulo'].iloc[0]
            }"
        )
        return jsonify({"status": "feito"}), 200
    else:
        print("Arquivo não encontrado:", caminho)
        return jsonify({"status": "erro"}), 404


@app.route('/pause')
def pausar():
    global tocando

    try:
        pygame.mixer.music.pause()
        tocando = False
        print("Música pausada.")
    except Exception:
        return jsonify({"status": "erro"}), 404
    return jsonify({"status": "pausado"}), 200


@app.route('/resume')
def resume():
    global tocando

    try:
        if not tocando:
            tocar_musica(tocar[0])
        else:
            pygame.mixer.music.unpause()

        tocando = True
        print("Música retomada.")
    except Exception:
        return jsonify({"status": "erro"}), 404
    return jsonify({"status": "retomado"}), 200


@app.route('/stop')
def stop():
    global tocando

    try:
        pygame.mixer.music.stop()
        tocando = False
        print("Música parada.")
    except Exception:
        return jsonify({"status": "erro"}), 404
    return jsonify({"status": "parado"}), 200


@app.route('/set_volume/<valor>')
def set_volume(valor):
    try:
        valor = float(valor)
        if 0.0 <= valor <= 1.0:
            pygame.mixer.music.set_volume(valor)
            print(f"Volume definido para {valor}")
            return jsonify({"volume": valor}), 200
        else:
            print("O volume deve estar entre 0.0 e 1.0")
            return jsonify({"erro": "Volume fora do intervalo 0.0 a 1.0"}), 404
    except Exception:
        return jsonify({"erro": "Volume deve ser um valor float."}), 404


@app.route('/get_volume')
def get_volume():
    return jsonify({"volume": pygame.mixer.music.get_volume()})


def carregar_musicas():
    global musicas
    # Verifica se o arquivo existe
    arquivo = "musicas.csv"
    if os.path.exists(arquivo):
        # Carrega o CSV existente
        musicas = pd.read_csv(arquivo)
        print("Arquivo existente carregado com sucesso.")
    else:
        # Cria um DataFrame vazio com as colunas especificadas
        musicas = pd.DataFrame(columns=["uuid", "titulo", "autor", "duracao"])
        musicas.to_csv(arquivo, index=False)
        print("Arquivo não encontrado. Novo arquivo criado:", arquivo)


#
# EXECUTANDO O SERVIDOR ##################################################
#

if __name__ == '__main__':
    carregar_musicas()
    app.run(debug=True, host='0.0.0.0', port=5050)
