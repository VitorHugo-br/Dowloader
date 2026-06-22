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

VIDEO_FORMATS = ('mp4', 'mkv', 'webm', 'mov', 'avi', 'wmv')
AUDIO_FORMATS = ('mp3', 'm4a', 'flac', 'wav', 'opus', 'aac', 'wma')
DEFAULT_FORMAT = 'mp3'

# Containers que não têm suporte amplo a áudio Opus/Vorbis (o padrão do YouTube).
# Para esses, forçamos a faixa de áudio a ser re-codificada para AAC.
FORMATOS_QUE_EXIGEM_AAC = ('mp4', 'mov', 'avi', 'wmv')


def is_video_format(fmt):
    return fmt in VIDEO_FORMATS


def is_audio_format(fmt):
    return fmt in AUDIO_FORMATS


def transformar_em_camel_case(texto):
    palavras = re.findall(r'[a-zA-Z0-9]+', texto)
    return ''.join(palavra.capitalize() for palavra in palavras)


def limpar_texto(texto):
    texto_limpo = re.sub(r'\s*\(.*?\)', '', texto)
    texto_limpo = re.sub(r'\s*\[.*?\]', '', texto)
    return re.sub(r'\s+', ' ', texto_limpo).strip()


def organizar_musica(caminho_arquivo_local):
    if not os.path.exists(caminho_arquivo_local):
        raise FileNotFoundError('O arquivo não foi encontrado após o download.')

    nome_arquivo = os.path.basename(caminho_arquivo_local)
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
    shutil.move(caminho_arquivo_local, caminho_final_completo)
    return caminho_final_completo


def baixar_e_organizar(url_musica, task_id=None, formato=None):
    if not url_musica or ('youtube' not in url_musica.lower() and 'youtu.be' not in url_musica.lower()):
        raise ValueError('URL inválida. Por favor, insira uma URL do YouTube.')

    formato = (formato or DEFAULT_FORMAT).strip().lower()

    if not is_video_format(formato) and not is_audio_format(formato):
        raise ValueError(f'Formato "{formato}" não é suportado.')

    eh_video = is_video_format(formato)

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
            mensagem = f'Download concluído. Convertendo para {formato.upper()}...'
            update_progress(task_id, percent=80, status='converting', message=mensagem, finished=False)

    if eh_video:
        precisa_aac = formato in FORMATOS_QUE_EXIGEM_AAC

        # Prioriza trilhas de áudio já em AAC/M4A quando o container final exige isso,
        # evitando baixar Opus e ter que reconverter. Mantém fallback para o melhor disponível.
        if precisa_aac:
            format_string = f'bestvideo[ext={formato}]+bestaudio[ext=m4a]/bestvideo+bestaudio[ext=m4a]/bestvideo+bestaudio/best'
        else:
            format_string = f'bestvideo[ext={formato}]+bestaudio/bestvideo+bestaudio/best'

        ydl_opts = {
            'format': format_string,
            'outtmpl': '%(title)s.%(ext)s',
            'noplaylist': True,
            'merge_output_format': formato,
            'postprocessors': [
                {
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': formato,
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

        # Garantia extra: se mesmo assim a faixa de áudio vier em Opus/Vorbis,
        # força a recodificação para AAC durante a mesclagem, já que muitos
        # players não tocam áudio Opus dentro de um container MP4/MOV/AVI/WMV.
        if precisa_aac:
            ydl_opts['postprocessor_args'] = {
                'merger': ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k'],
            }
    else:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': '%(title)s.%(ext)s',
            'noplaylist': True,
            'postprocessors': [
                {
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': formato,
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
        caminho_arquivo_local = f'{nome_base}.{formato}'
        caminho_final = organizar_musica(caminho_arquivo_local)

        if task_id is not None:
            update_progress(task_id, percent=100, status='finished', message=f'Download em {formato.upper()} concluído.', finished=True, success=True)

        return caminho_final