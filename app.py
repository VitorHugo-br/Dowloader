import os
import re
import shutil
import yt_dlp as yt

DIRETORIO_BASE = r"D:\MusicasParaAMae"

def transformar_em_camel_case(texto):
    palavras = re.findall(r'[a-zA-Z0-9]+', texto)
    return "".join(palavra.capitalize() for palavra in palavras)

def limpar_texto(texto):
    # Remove () e [] e os espaços extras que sobrarem
    texto_limpo = re.sub(r'\s*\(.*?\)', '', texto)
    texto_limpo = re.sub(r'\s*\[.*?\]', '', texto_limpo)
    return re.sub(r'\s+', ' ', texto_limpo).strip()

exit = False
while not exit:

    url_musica = input("Digite a URL da música: ")
    
    if not 'youtube' in url_musica.lower():
        print("URL inválida. Por favor, insira uma URL do YouTube.")
        continue
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': '%(title)s.%(ext)s',
        'noplaylist': True,
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            },
            {
                'key': 'FFmpegMetadata',
                'add_metadata': True,
            }
        ],
        'js_runtimes': {
            'node': {}
        },
        'ffmpeg_location': r'C:\Users\vitor\AppData\Local\ffmpegio\ffmpeg-downloader\ffmpeg\bin',
    }
    
    with yt.YoutubeDL(ydl_opts) as ydl:
        try:
            # 1. Extrai as informações do vídeo antes do download para sabermos o título original
            info = ydl.extract_info(url_musica, download=True)
            nome_arquivo_esperado = ydl.prepare_filename(info)
            
            # 2. Descobre qual seria o nome do arquivo com a extensão .mp3
            nome_base, _ = os.path.splitext(nome_arquivo_esperado)
            caminho_mp3_local = nome_base + '.mp3'
            
            # 3. Executa a movimentação apenas se o arquivo .mp3 gerado existir na pasta do script
            if os.path.exists(caminho_mp3_local):
                nome_arquivo = os.path.basename(caminho_mp3_local)
                nome_arquivo_limpo = limpar_texto(nome_arquivo)

                # Procura por hífen (-), en-dash (–) ou em-dash (—)
                traco_encontrado = re.search(r'[-–—]', nome_arquivo_limpo)

                if traco_encontrado:
                    # Divide o texto exatamente na posição do traço que foi encontrado
                    banda = nome_arquivo_limpo.split(traco_encontrado.group(0))[0].strip()
                else:
                    banda = "Outros"

                pasta_camel = transformar_em_camel_case(banda)
                caminho_pasta_final = os.path.join(DIRETORIO_BASE, pasta_camel)

                # Cria a pasta caso não exista
                if not os.path.exists(caminho_pasta_final):
                    os.makedirs(caminho_pasta_final)

                caminho_final_completo = os.path.join(caminho_pasta_final, nome_arquivo_limpo)

                # Move estritamente o arquivo MP3 final para a pasta definitiva
                shutil.move(caminho_mp3_local, caminho_final_completo)
                print(f"\nMúsica organizada com sucesso em: {caminho_final_completo}\n")
            else:
                print("Aviso: O download terminou, mas o arquivo MP3 correspondente não foi localizado.")
                
        except Exception as e:
            print(f"Erro durante o processo: {e}")
            continue