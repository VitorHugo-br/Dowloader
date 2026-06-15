import os
import threading

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import DownloadRecord
from .progress import create_task, get_progress, update_progress
from .utils import baixar_e_organizar


def home(request):
    context = {}
    records = DownloadRecord.objects.all()[:10]
    context['records'] = records
    return render(request, 'downloader/home.html', context)


def _download_thread(url, task_id, record_id):
    try:
        caminho_final = baixar_e_organizar(url, task_id=task_id)
        record = DownloadRecord.objects.get(id=record_id)
        record.title = os.path.basename(caminho_final)
        record.final_path = caminho_final
        record.status = DownloadRecord.STATUS_SUCCESS
        record.error_message = ''
        record.save()
        update_progress(task_id, percent=100, status='finished', message='Download concluído.', finished=True, success=True)
    except Exception as e:
        record = DownloadRecord.objects.get(id=record_id)
        record.status = DownloadRecord.STATUS_ERROR
        record.error_message = str(e)
        record.save()
        update_progress(task_id, percent=100, status='error', message=str(e), finished=True, success=False)


@require_POST
def start_download(request):
    url = request.POST.get('url', '').strip()
    if not url:
        return JsonResponse({'error': 'URL não informada.'}, status=400)

    task_id = create_task()
    record = DownloadRecord.objects.create(url=url, status=DownloadRecord.STATUS_PENDING)
    thread = threading.Thread(target=_download_thread, args=(url, task_id, record.id), daemon=True)
    thread.start()

    return JsonResponse({'task_id': task_id})


def download_progress(request, task_id):
    status = get_progress(task_id)
    if status is None:
        return JsonResponse({'error': 'Tarefa de download não encontrada.'}, status=404)
    return JsonResponse(status)
