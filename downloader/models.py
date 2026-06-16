from django.db import models


class DownloadRecord(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_SUCCESS = 'success'
    STATUS_ERROR = 'error'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendente'),
        (STATUS_SUCCESS, 'Concluído'),
        (STATUS_ERROR, 'Erro'),
    ]

    url = models.URLField('URL', max_length=500)
    title = models.CharField('Título', max_length=255, blank=True)
    final_path = models.TextField('Caminho final', blank=True)
    status = models.CharField('Status', max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING)
    error_message = models.TextField('Mensagem de erro', blank=True)
    created_at = models.DateTimeField('Data de criação', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.url} ({self.status})'


class DownloadSettings(models.Model):
    """Configurações globais de download"""
    download_directory = models.TextField('Diretório de download', default=r"D:\MusicasParaAMae")
    updated_at = models.DateTimeField('Última atualização', auto_now=True)

    class Meta:
        verbose_name = 'Configuração de Download'
        verbose_name_plural = 'Configurações de Download'

    def __str__(self):
        return f'Diretório: {self.download_directory}'

    @classmethod
    def get_settings(cls):
        """Retorna a instância única de configurações"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
