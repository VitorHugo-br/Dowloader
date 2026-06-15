import threading

_progress_data = {}
_progress_lock = threading.Lock()


def create_task():
    import uuid
    task_id = uuid.uuid4().hex
    with _progress_lock:
        _progress_data[task_id] = {
            'percent': 0,
            'status': 'pending',
            'message': 'Aguardando início do download...',
            'finished': False,
            'success': False,
        }
    return task_id


def update_progress(task_id, percent=None, status=None, message=None, finished=None, success=None):
    with _progress_lock:
        task = _progress_data.get(task_id)
        if task is None:
            return
        if percent is not None:
            task['percent'] = percent
        if status is not None:
            task['status'] = status
        if message is not None:
            task['message'] = message
        if finished is not None:
            task['finished'] = finished
        if success is not None:
            task['success'] = success


def get_progress(task_id):
    with _progress_lock:
        task = _progress_data.get(task_id)
        return dict(task) if task is not None else None
