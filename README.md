# 🎵 YouTube Downloader com Django

Um projeto Django para fazer download de músicas do YouTube, convertê-las para MP3 e organizá-las automaticamente em pastas por artista.

## 📋 Requisitos

Antes de começar, certifique-se de ter instalado:

- **Python 3.8+** (recomendado 3.10 ou superior)
  - Download: https://www.python.org/downloads/
  - **Importante no Windows**: Marque a opção "Add Python to PATH" durante a instalação

- **FFmpeg** (necessário para converter áudio)
  - Download: https://ffmpeg.org/download.html
  - Ou use: `ffmpegio` (https://github.com/jonycheung/ffmpeg-downloader)

- **Git** (opcional, para clonar o repositório)
  - Download: https://git-scm.com/download/win

## 🚀 Guia de Instalação Passo a Passo

### 1️⃣ Clone ou baixe o projeto

**Opção A - Com Git:**
```powershell
git clone https://github.com/VitorHugo-br/Dowloader.git
cd Dowloader
```

**Opção B - Sem Git:**
- Baixe o arquivo ZIP do repositório
- Extraia na pasta desejada
- Abra o PowerShell nessa pasta

### 2️⃣ Crie um ambiente virtual

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD/Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Você saberá que o ambiente virtual está ativo quando ver `(.venv)` no início da linha do terminal.

### 3️⃣ Instale as dependências Python

Com o ambiente virtual ativo, execute:

```powershell
pip install -r requirements.txt
```

Ou instale manualmente:

```powershell
pip install Django==6.0.6
pip install yt-dlp
```

### 4️⃣ Configure o FFmpeg (Importante!)

**Opção A - FFmpeg já instalado e no PATH:**
Se o FFmpeg está funcionando, pule para a próxima etapa.

**Opção B - Usar ffmpegio (Recomendado para Windows):**
```powershell
pip install ffmpegio
python -m ffmpegio.ffmpeg_downloader install
```

**Opção C - Instalar FFmpeg manualmente:**
- Baixe de https://ffmpeg.org/download.html
- Extraia em um local fixo (ex: `C:\ffmpeg`)
- Adicione ao PATH do Windows ou configure em `downloader/utils.py`

### 5️⃣ Configure o diretório de saída (Opcional)

Edite o arquivo `downloader/utils.py` e altere a linha:

```python
DIRETORIO_BASE = r"D:\MusicasParaAMae"
```

Para o caminho desejado em seu computador, por exemplo:

```python
DIRETORIO_BASE = r"C:\Users\seu_usuario\Music\Downloads"
```

Ou no Linux/Mac:

```python
DIRETORIO_BASE = "/home/seu_usuario/Musicas"
```

### 6️⃣ Crie o banco de dados

Execute as migrações:

```powershell
python manage.py migrate
```

Você verá mensagens como:
```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, downloader, sessions
```

### 7️⃣ Crie um superusuário (Opcional)

Para acessar o painel admin do Django:

```powershell
python manage.py createsuperuser
```

Siga as instruções na tela para criar seu usuário.

## ▶️ Como Rodar o Projeto

### Inicie o servidor Django

Com o ambiente virtual ativado:

```powershell
python manage.py runserver
```

Você verá uma mensagem como:
```
Starting development server at http://127.0.0.1:8000/
```

### Acesse a aplicação

Abra seu navegador e vá para:
- **Página inicial:** http://127.0.0.1:8000/
- **Admin (se criou superusuário):** http://127.0.0.1:8000/admin/

## 📖 Como Usar a Aplicação

### 1. Fazer um Download

1. Abra a página principal em http://127.0.0.1:8000/
2. Cole uma URL do YouTube no campo de entrada
3. Clique em "Baixar"
4. Acompanhe o progresso do download
5. A música será salva em `DIRETORIO_BASE/NomeDoArtista/`

### 2. Acompanhar Downloads

- A página mostra os 10 últimos downloads
- Status: **Pendente** → **Concluído** ou **Erro**
- Mensagens de erro aparecem se algo der errado

### 3. Painel Admin

Acesse em http://127.0.0.1:8000/admin/ para:
- Ver todos os downloads realizados
- Filtrar por status
- Ver títulos e caminhos dos arquivos

## 🛑 Parar o Servidor

Pressione `Ctrl + C` no terminal onde o servidor está rodando.

## 🔧 Solução de Problemas

### ❌ Erro: "Python não encontrado"

**Solução:** Python não está no PATH. Reinstale marcando "Add Python to PATH".

### ❌ Erro: "FFmpeg não encontrado"

**Solução:** 
- Verifique se FFmpeg está instalado
- Execute: `ffmpeg -version`
- Se não funcionar, instale via `ffmpegio` ou configure o caminho em `utils.py`

### ❌ Erro: "Arquivo MP3 não encontrado após download"

**Solução:**
- Verifique se FFmpeg está instalado corretamente
- Confira se o URL é válido e tem áudio
- Veja a mensagem de erro no admin

### ❌ Erro: "DIRETORIO_BASE não existe"

**Solução:**
- Altere o caminho em `downloader/utils.py` para um diretório existente
- Use: `C:\Users\seu_usuario\Music` ou similar

### ❌ Porta 8000 já está em uso

**Solução:** Use outra porta:
```powershell
python manage.py runserver 8001
```

## 📁 Estrutura do Projeto

```
youtube-downloader/
├── manage.py                 # Gerenciador do Django
├── db.sqlite3               # Banco de dados
├── requirements.txt         # Dependências Python
├── README.md               # Este arquivo
├── DEPENDENCIES.txt        # Informações sobre dependências
│
├── proyecto/               # Configurações do Django
│   ├── settings.py        # Configurações principais
│   ├── urls.py            # URLs principais
│   ├── asgi.py
│   └── wsgi.py
│
└── downloader/            # App principal
    ├── models.py          # Modelo DownloadRecord
    ├── views.py           # Views (página e API)
    ├── utils.py           # Funções de download e organização
    ├── progress.py        # Sistema de progresso
    ├── urls.py            # URLs da app
    ├── migrations/        # Migrações do banco de dados
    ├── static/
    │   └── downloader/
    │       ├── style.css   # Estilos
    │       └── script.js   # JavaScript (AJAX)
    └── templates/
        └── downloader/
            └── home.html   # Página principal
```

## 🎯 Funcionalidades Principais

✅ Download de músicas do YouTube  
✅ Conversão automática para MP3 320kbps  
✅ Organização automática por artista  
✅ Interface web intuitiva  
✅ Acompanhamento de progresso em tempo real  
✅ Painel administrativo  
✅ Histórico de downloads  
✅ Tratamento de erros  

## 🔐 Notas de Segurança

Este é um projeto de desenvolvimento. Para usar em produção:

1. Altere `DEBUG = False` em `proyecto/settings.py`
2. Configure `ALLOWED_HOSTS` com seu domínio
3. Use uma chave secreta segura
4. Configure um banco de dados robusto (PostgreSQL, MySQL)
5. Use um servidor WSGI (Gunicorn, uWSGI)
6. Implemente HTTPS
7. Adicione autenticação e permissões

## 📝 Dicas Úteis

- **Parar o servidor:** `Ctrl + C`
- **Ativar ambiente virtual novamente:** `.\.venv\Scripts\Activate.ps1`
- **Ver logs do download:** Confira a mensagem de erro no admin
- **Limpar banco de dados:** Delete `db.sqlite3` e execute `migrate` novamente
- **Entrar no shell interativo:** `python manage.py shell`

## 🤝 Contribuições

Encontrou um bug ou tem sugestões? Abra uma issue ou pull request no GitHub!

## 📄 Licença

Este projeto é open-source. Use livremente!

## 👨‍💻 Autor

Vitor Hugo - https://github.com/VitorHugo-br

---

**Precisa de ajuda?** Confira os erros comuns acima ou abra uma issue no repositório!
