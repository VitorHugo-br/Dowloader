import os
import re
import shutil
import yt_dlp as yt

from .progress import update_progress


def get_download_directory():
    """Retorna o diretório de download configurado"""
    from .models import DownloadSettings
    settings = DownloadSettings.get_settings()
    return settings.download_directory


FFMPEG_LOCATION = r"C:\Users\vitor\AppData\Local\ffmpegio\ffmpeg-downloader\ffmpeg\bin"


def transformar_em_camel_case(texto):
    palavras = re.findall(r'[a-zA-Z0-9]+', texto)
    return ''.join(palavra.capitalize() for palavra in palavras)


def limpar_texto(texto):
    texto_limpo = re.sub(r'\s*\(.*?\)', '', texto)
    texto_limpo = re.sub(r'\s*\[.*?\]', '', texto)
    return re.sub(r'\s+', ' ', texto_limpo).strip()


def organizar_musica(caminho_mp3_local):
    if not os.path.exists(caminho_mp3_local):
        raise FileNotFoundError('O arquivo MP3 não foi encontrado após o download.')

    nome_arquivo = os.path.basename(caminho_mp3_local)
    nome_arquivo_limpo = limpar_texto(nome_arquivo)
    traco_encontrado = re.search(r'[-–—]', nome_arquivo_limpo)

    if traco_encontrado:
        banda = nome_arquivo_limpo.split(traco_encontrado.group(0))[0].strip()
        if not banda:
            banda = 'Outros'
    else:
        banda = 'Outros'

    pasta_camel = transformar_em_camel_case(banda)
    diretorio_base = get_download_directory()
    caminho_pasta_final = os.path.join(diretorio_base, pasta_camel)
    os.makedirs(caminho_pasta_final, exist_ok=True)

    caminho_final_completo = os.path.join(caminho_pasta_final, nome_arquivo_limpo)
    shutil.move(caminho_mp3_local, caminho_final_completo)
    return caminho_final_completo


def baixar_e_organizar(url_musica, task_id=None):
    if not url_musica or ('youtube' not in url_musica.lower() and 'youtu.be' not in url_musica.lower()):
        raise ValueError('URL inválida. Por favor, insira uma URL do YouTube.')

    def progress_hook(info):
        if task_id is None:
            return

        status = info.get('status')
        if status == 'downloading':
            total = info.get('total_bytes') or info.get('total_bytes_estimate') or 0
            downloaded = info.get('downloaded_bytes', 0)
            percent = int(downloaded / total * 100) if total else 0
            update_progress(task_id, percent=percent, status='downloading', message='Baixando...', finished=False)
        elif status == 'finished':
            update_progress(task_id, percent=80, status='converting', message='Download concluído. Convertendo para MP3...', finished=False)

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
            },
        ],
        'js_runtimes': {
            'node': {},
        },
        'ffmpeg_location': FFMPEG_LOCATION,
    }

    if task_id is not None:
        ydl_opts['progress_hooks'] = [progress_hook]
        update_progress(task_id, percent=0, status='pending', message='Iniciando download...', finished=False)

    with yt.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url_musica, download=True)
        nome_arquivo_esperado = ydl.prepare_filename(info)
        nome_base, _ = os.path.splitext(nome_arquivo_esperado)
        caminho_mp3_local = nome_base + '.mp3'
        caminho_final = organizar_musica(caminho_mp3_local)

        if task_id is not None:
            update_progress(task_id, percent=100, status='finished', message='Download concluído.', finished=True, success=True)

        return caminho_final
