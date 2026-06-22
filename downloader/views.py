import os
import threading

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST, require_http_methods

from .models import DownloadRecord, DownloadSettings
from .progress import create_task, get_progress, update_progress
from .utils import baixar_e_organizar, VIDEO_FORMATS, AUDIO_FORMATS, DEFAULT_FORMAT


def home(request):
    context = {}
    records = DownloadRecord.objects.all()[:10]
    settings = DownloadSettings.get_settings()
    context['records'] = records
    context['current_directory'] = settings.download_directory
    return render(request, 'downloader/home.html', context)


def _download_thread(url, task_id, record_id, formato):
    try:
        caminho_final = baixar_e_organizar(url, task_id=task_id, formato=formato)
        record = DownloadRecord.objects.get(id=record_id)
        record.title = os.path.basename(caminho_final)
        record.final_path = caminho_final
        record.status = DownloadRecord.STATUS_SUCCESS
        record.error_message = ''
        record.save()
        update_progress(task_id, percent=100, status='finished', message=f'Download em {formato.upper()} concluído.', finished=True, success=True)
    except Exception as e:
        record = DownloadRecord.objects.get(id=record_id)
        record.status = DownloadRecord.STATUS_ERROR
        record.error_message = str(e)
        record.save()
        update_progress(task_id, percent=100, status='error', message=str(e), finished=True, success=False)


@require_POST
def start_download(request):
    url = request.POST.get('url', '').strip()
    formato = request.POST.get('format', DEFAULT_FORMAT).strip().lower()

    if not url:
        return JsonResponse({'error': 'URL não informada.'}, status=400)

    if formato not in (*VIDEO_FORMATS, *AUDIO_FORMATS):
        return JsonResponse({'error': f'Formato "{formato}" não é suportado.'}, status=400)

    task_id = create_task()
    record = DownloadRecord.objects.create(url=url, status=DownloadRecord.STATUS_PENDING)
    thread = threading.Thread(target=_download_thread, args=(url, task_id, record.id, formato), daemon=True)
    thread.start()

    return JsonResponse({'task_id': task_id})


def download_progress(request, task_id):
    status = get_progress(task_id)
    if status is None:
        return JsonResponse({'error': 'Tarefa de download não encontrada.'}, status=404)
    return JsonResponse(status)


@require_http_methods(['GET', 'POST'])
def download_directory(request):
    """Obtém ou define o diretório de download"""
    settings = DownloadSettings.get_settings()

    if request.method == 'POST':
        directory = request.POST.get('directory', '').strip()
        validate_only = request.POST.get('validate_only', '0').strip() == '1'

        if not directory:
            return JsonResponse({'error': 'Diretório não informado.'}, status=400)

        # Basic sanity check: reject paths that are clearly not absolute
        if not os.path.isabs(directory):
            return JsonResponse({'error': 'Informe um caminho absoluto (ex: D:\\Músicas).'}, status=400)

        exists = os.path.isdir(directory)

        if validate_only:
            # Just check if the path is usable — try creating it temporarily
            try:
                os.makedirs(directory, exist_ok=True)
                # If it was newly created and we're only validating, remove it
                # only if it was empty and didn't exist before
                if not exists and os.path.isdir(directory):
                    try:
                        os.rmdir(directory)  # only removes if empty
                    except OSError:
                        pass  # not empty, leave it
                return JsonResponse({'valid': True, 'exists': exists})
            except Exception as e:
                return JsonResponse({'error': f'Caminho inválido: {str(e)}'}, status=400)

        # Actual save
        try:
            os.makedirs(directory, exist_ok=True)
            settings.download_directory = directory
            settings.save()
            return JsonResponse({'success': True, 'directory': directory})
        except Exception as e:
            return JsonResponse({'error': f'Erro ao salvar diretório: {str(e)}'}, status=400)

    return JsonResponse({'directory': settings.download_directory})