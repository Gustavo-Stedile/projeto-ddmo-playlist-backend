import os
import uuid
import shutil
import pandas as pd
from mutagen.mp3 import MP3
from mutagen.id3 import ID3

# Caminhos base
diretorio_musicas = "musicas"
pasta_destino = "mp3"
arquivo_csv = "musicas.csv"

# Garante que a pasta de destino exista
os.makedirs(pasta_destino, exist_ok=True)

# Cria o DataFrame com as colunas desejadas
df = pd.DataFrame(columns=["uuid", "titulo", "autor", "duracao"])

# Percorre o diretório e seus subdiretórios
for raiz, _, arquivos in os.walk(diretorio_musicas):
    for arquivo in arquivos:
        if arquivo.lower().endswith(".mp3"):
            caminho_completo = os.path.join(raiz, arquivo)

            # Gera UUID baseado no caminho do arquivo (estável)
            id_unico = str(uuid.uuid5(uuid.NAMESPACE_URL, caminho_completo))

            # Extrai o título do nome do arquivo
            titulo = os.path.splitext(arquivo)[0]

            # Extrai metadados usando Mutagen
            try:
                audio = MP3(caminho_completo)
                duracao = round(audio.info.length, 2)  # duração em segundos
                tags = ID3(caminho_completo)
                autor = tags.get("TPE1", None)
                autor = autor.text[0] if autor else "Desconhecido"
            except Exception:
                duracao = 0.0
                autor = "Desconhecido"

            # Novo nome de arquivo com UUID
            novo_nome = f"{id_unico}.mp3"
            destino = os.path.join(pasta_destino, novo_nome)

            # Copia o arquivo para a pasta de destino
            shutil.copy2(caminho_completo, destino)

            # Adiciona os dados ao DataFrame
            df.loc[len(df)] = [id_unico, titulo, autor, duracao]

# Salva o DataFrame no CSV
df.to_csv(arquivo_csv, index=False, encoding="utf-8")
print(f"\nProcesso concluído. {len(df)} músicas registradas em '{arquivo_csv}'.")
