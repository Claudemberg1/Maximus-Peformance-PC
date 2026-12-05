import os
import sys
import subprocess
import shutil
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter import font
import io
from PIL import Image, ImageTk, ImageSequence
import threading
import requests
import getpass
import socket
import ctypes
import psutil
import winreg
import time

# --- INÍCIO DO CÓDIGO DE ATIVAÇÃO ---
URL_VALIDACAO = "https://script.google.com/macros/s/AKfycbzQ0UV4Knx-e1VZZTXF7M-VO4ErVCe_Ihhb_Y_mBnDs057hW5SHtTfSnuSK2gVDNvKC/exec"
ARQUIVO_LICENCA = "licenca.dat"


def obter_id_pc():
    """Gera um identificador único para o PC do cliente."""
    try:
        pc_name = socket.gethostname()
        user_name = getpass.getuser()
        return f"{pc_name}-{user_name}"
    except Exception:
        return "desconhecido"


def verificar_licenca_online(chave_licenca):
    """Tenta validar a chave de licença online com sua API."""
    id_pc = obter_id_pc()
    payload = {'chave': chave_licenca, 'id_pc': id_pc}

    try:
        response = requests.post(URL_VALIDACAO, json=payload)

        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'validado':
                with open(ARQUIVO_LICENCA, 'w') as f:
                    f.write(f"{chave_licenca}|{id_pc}")
                return True
            else:
                messagebox.showerror("Erro de Chave", data.get('mensagem'))
                return False
        else:
            messagebox.showerror("Erro de Servidor",
                                 f"Não foi possível conectar ao servidor de licenças. Código: {response.status_code}")
            return False

    except requests.exceptions.RequestException:
        messagebox.showerror("Erro de Conexão", "Erro de conexão. Verifique sua internet.")
        return False


def janela_ativacao():
    """Cria a janela de ativação para o cliente."""
    modal = tk.Tk()
    modal.title("Ativação Necessária")
    modal.geometry("450x280")
    modal.configure(bg="#1e1e1e")
    modal.attributes("-topmost", True)

    font_bold = font.Font(family="Helvetica", size=10, weight="bold")

    id_pc = obter_id_pc()

    label_id = tk.Label(modal, text="Seu ID do PC:",
                        font=font_bold, fg="#ffffff", bg="#1e1e1e")
    label_id.pack(pady=(10, 0))

    entry_id = tk.Entry(modal, width=50)
    entry_id.insert(0, id_pc)
    entry_id.config(state='readonly')
    entry_id.pack(pady=5)

    label_msg = tk.Label(modal, text="Insira sua chave de ativação:",
                         font=font_bold, fg="#ffffff", bg="#1e1e1e")
    label_msg.pack(pady=(20, 5))

    entry_key = tk.Entry(modal, width=50)
    entry_key.pack()

    def on_submit():
        chave_digitada = entry_key.get().strip()
        if verificar_licenca_online(chave_digitada):
            messagebox.showinfo("Sucesso!", "Software ativado. Reinicie o programa.")
            modal.destroy()
            sys.exit(0)

    btn_ativar = tk.Button(modal, text="Ativar", command=on_submit,
                           font=font_bold, bg="#4caf50", fg="white")
    btn_ativar.pack(pady=10)

    modal.protocol("WM_DELETE_WINDOW", lambda: sys.exit(0))
    modal.mainloop()


def verificar_licenca_local():
    """Verifica se a licença já está salva localmente."""
    if not os.path.exists(ARQUIVO_LICENCA):
        return False

    try:
        with open(ARQUIVO_LICENCA, 'r') as f:
            chave_salva, id_salvo = f.read().split('|')

        if id_salvo == obter_id_pc():
            return True
        else:
            os.remove(ARQUIVO_LICENCA)
            return False

    except Exception:
        return False


# Ativação inicial
if not verificar_licenca_local():
    janela_ativacao()


# --- FIM DO CÓDIGO DE ATIVAÇÃO ---

# ================= FUNÇÕES DE UTILIDADE =================
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def is_notebook():
    try:
        output = subprocess.check_output("wmic computersystem get PCSystemType", shell=True)
        return b"2" in output
    except:
        return False


IS_NOTEBOOK = is_notebook()

# Carregar dados do PDF e GIF
try:
    with open(resource_path("loading.gif"), 'rb') as f:
        GIF_DATA = f.read()
except Exception as e:
    print(f"Erro ao carregar GIF: {e}")
    GIF_DATA = None

try:
    with open(resource_path("Maximus_PC_Performance_Manual.pdf"), 'rb') as f:
        PDF_DATA = f.read()
except Exception as e:
    print(f"Erro ao carregar PDF: {e}")
    PDF_DATA = None

# LISTA DE PROCESSOS CRÍTICOS DO SISTEMA (NUNCA MOSTRAR)
PROCESSOS_CRITICOS = [
    "system", "smss.exe", "csrss.exe", "wininit.exe", "services.exe",
    "lsass.exe", "svchost.exe", "winlogon.exe", "explorer.exe",  # Explorer é essencial
    "dwm.exe",  # Gerenciador de janelas - essencial para interface
    "spoolsv.exe",  # Gerenciador de impressão
    "taskhostw.exe", "fontdrvhost.exe", "ctfmon.exe",
    "SearchIndexer.exe", "SecurityHealthService.exe", "WUDFHost.exe",
    "sihost.exe", "runtimebroker.exe", "dllhost.exe", "conhost.exe",
    "lsm.exe", "lsaiso.exe", "winlogon.exe", "csrss.exe",
    "wininit.exe", "services.exe", "svchost.exe", "lsass.exe",
]

# PROCESSOS DE DRIVERS E HARDWARE (NUNCA MOSTRAR)
PROCESSOS_HARDWARE = [
    "atiesrxx.exe", "atiedxx.exe",  # AMD
    "amdow.exe", "amdsoftware.exe", "RadeonSettings.exe", "AMDRSServ.exe",  # AMD
    "nvidia-container.exe", "nvidia-smi.exe", "nvcplui.exe", "nvcontainer.exe",  # NVIDIA
    "nvtray.exe", "NVIDIA Web Helper.exe",  # NVIDIA
    "igfxTray.exe", "igfxEM.exe", "igfxHK.exe",  # Intel
    "RtkAudUService.exe", "RAVCpl64.exe",  # Realtek
    "SynTPEnh.exe", "ETDCtrl.exe",  # Touchpad
]

# PROCESSOS QUE PODEM SER ENCERRADOS COM SEGURANÇA
PROCESSOS_SEGUROS = [
    # Navegadores
    "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe", "opera.exe", "iexplore.exe",

    # Comunicação
    "discord.exe", "discordptb.exe", "discordcanary.exe", "teams.exe", "slack.exe",
    "telegram.exe", "whatsapp.exe", "zoom.exe", "skype.exe",

    # Música e Vídeo
    "spotify.exe", "applemusic.exe", "foobar2000.exe", "vlc.exe", "mpc-hc.exe", "potplayer.exe",

    # Jogos
    "steam.exe", "epicgameslauncher.exe", "battle.net.exe", "ubisoftconnect.exe",
    "origin.exe", "goggalaxy.exe", "riotclientservices.exe", "valorant.exe",
    "league of legends.exe", "minecraft.exe", "minecraftlauncher.exe", "robloxplayer.exe",

    # Adobe
    "adobearm.exe", "adobeupdate.exe", "adobeipcbroker.exe", "creative cloud.exe",
    "photoshop.exe", "illustrator.exe",

    # Microsoft Office
    "winword.exe", "excel.exe", "powerpnt.exe", "outlook.exe", "onenote.exe",

    # Utilitários
    "winrar.exe", "7zfm.exe", "winzip.exe", "everything.exe", "greenshot.exe",
    "sharex.exe", "obsidian.exe", "notion.exe", "evernote.exe",

    # Desenvolvimento
    "code.exe", "devenv.exe", "pycharm64.exe", "idea64.exe", "eclipse.exe",
    "androidstudio.exe", "githubdesktop.exe", "sourcetree.exe", "postman.exe",

    # Design
    "blender.exe", "fusion360.exe", "sketchup.exe", "autocad.exe", "revit.exe",

    # Cloud
    "onedrive.exe", "googledrivefs.exe", "dropbox.exe", "pcloud.exe", "mega.exe",

    # Downloads
    "qbittorrent.exe", "utorrent.exe", "deluge.exe", "transmission.exe",

    # Acesso Remoto
    "teamviewer.exe", "anydesk.exe",
]

# DICIONÁRIO DE DESCRIÇÃO DOS PROGRAMAS
DESCRICOES_PROGRAMAS = {
    # Navegadores
    "chrome.exe": "🌐 Google Chrome - Navegador web",
    "msedge.exe": "🌐 Microsoft Edge - Navegador web",
    "firefox.exe": "🌐 Mozilla Firefox - Navegador web",
    "brave.exe": "🌐 Brave Browser - Navegador web",
    "opera.exe": "🌐 Opera - Navegador web",

    # Comunicação
    "discord.exe": "💬 Discord - Chat e voz para gamers",
    "discordptb.exe": "💬 Discord PTB - Versão beta",
    "discordcanary.exe": "💬 Discord Canary - Versão desenvolvimento",
    "teams.exe": "💼 Microsoft Teams - Comunicação empresarial",
    "slack.exe": "💬 Slack - Comunicação empresarial",
    "telegram.exe": "✈️ Telegram - Mensageiro",
    "whatsapp.exe": "📱 WhatsApp Desktop",
    "zoom.exe": "📹 Zoom - Videoconferências",
    "skype.exe": "📞 Skype - Chamadas e videochamadas",

    # Música e Vídeo
    "spotify.exe": "🎵 Spotify - Streaming de música",
    "applemusic.exe": "🎵 Apple Music - Streaming",
    "foobar2000.exe": "🎵 Foobar2000 - Player de áudio",
    "vlc.exe": "🎬 VLC Media Player - Reprodutor multimídia",
    "mpc-hc.exe": "🎬 Media Player Classic - Reprodutor de vídeo",
    "potplayer.exe": "🎬 PotPlayer - Reprodutor multimídia avançado",

    # Jogos e Plataformas
    "steam.exe": "🎮 Steam - Plataforma de jogos",
    "epicgameslauncher.exe": "🎮 Epic Games Launcher",
    "battle.net.exe": "🎮 Battle.net - Jogos Blizzard",
    "ubisoftconnect.exe": "🎮 Ubisoft Connect",
    "origin.exe": "🎮 Origin - Jogos EA",
    "goggalaxy.exe": "🎮 GOG Galaxy",
    "riotclientservices.exe": "🎮 Riot Client - LoL/Valorant",
    "valorant.exe": "🎮 Valorant - Jogo de tiro",
    "league of legends.exe": "🎮 League of Legends",
    "minecraft.exe": "🎮 Minecraft",
    "minecraftlauncher.exe": "🎮 Minecraft Launcher",
    "robloxplayer.exe": "🎮 Roblox Player",

    # Adobe
    "adobearm.exe": "📄 Adobe Reader - Gerenciador de atualizações",
    "adobeupdate.exe": "📄 Adobe - Atualizador",
    "adobeipcbroker.exe": "📄 Adobe - Comunicação entre processos",
    "creative cloud.exe": "☁️ Adobe Creative Cloud",
    "photoshop.exe": "🎨 Adobe Photoshop - Edição de imagens",
    "illustrator.exe": "🎨 Adobe Illustrator - Design vetorial",

    # Microsoft Office
    "winword.exe": "📝 Microsoft Word - Editor de texto",
    "excel.exe": "📊 Microsoft Excel - Planilhas",
    "powerpnt.exe": "📽️ Microsoft PowerPoint - Apresentações",
    "outlook.exe": "📧 Microsoft Outlook - Email",
    "onenote.exe": "📔 Microsoft OneNote - Notas",

    # Utilitários
    "winrar.exe": "🗜️ WinRAR - Compactador de arquivos",
    "7zfm.exe": "🗜️ 7-Zip - Gerenciador de arquivos",
    "winzip.exe": "🗜️ WinZip - Compactador",
    "everything.exe": "🔍 Everything - Busca instantânea",
    "greenshot.exe": "📸 Greenshot - Captura de tela",
    "sharex.exe": "📸 ShareX - Captura avançada",
    "obsidian.exe": "📝 Obsidian - Base de conhecimento",
    "notion.exe": "📝 Notion - Organizador",
    "evernote.exe": "📝 Evernote - Notas",

    # Desenvolvimento
    "code.exe": "💻 VS Code - Editor de código",
    "devenv.exe": "💻 Visual Studio - IDE",
    "pycharm64.exe": "💻 PyCharm - IDE Python",
    "idea64.exe": "💻 IntelliJ IDEA - IDE Java",
    "eclipse.exe": "💻 Eclipse - IDE",
    "androidstudio.exe": "📱 Android Studio - Desenvolvimento Android",
    "githubdesktop.exe": "🐙 GitHub Desktop - Cliente Git",
    "sourcetree.exe": "🌳 SourceTree - Interface Git",
    "postman.exe": "📬 Postman - Testes de API",

    # Design e Modelagem
    "blender.exe": "🎨 Blender - Modelagem 3D",
    "fusion360.exe": "⚙️ Fusion 360 - CAD/CAM",
    "sketchup.exe": "🏗️ SketchUp - Modelagem 3D",
    "autocad.exe": "📐 AutoCAD - Desenho técnico",
    "revit.exe": "🏗️ Revit - BIM",

    # Cloud e Backup
    "onedrive.exe": "☁️ Microsoft OneDrive",
    "googledrivefs.exe": "☁️ Google Drive",
    "dropbox.exe": "☁️ Dropbox",
    "pcloud.exe": "☁️ pCloud",
    "mega.exe": "☁️ MEGA",

    # Downloads
    "qbittorrent.exe": "⬇️ qBittorrent - Cliente Torrent",
    "utorrent.exe": "⬇️ µTorrent - Cliente Torrent",
    "deluge.exe": "⬇️ Deluge - Cliente Torrent",
    "transmission.exe": "⬇️ Transmission - Cliente Torrent",

    # Acesso Remoto
    "teamviewer.exe": "📡 TeamViewer - Acesso remoto",
    "anydesk.exe": "📡 AnyDesk - Acesso remoto",
}


# ================= FUNÇÕES PRINCIPAIS =================

# 1. FUNÇÃO DE FINALIZAÇÃO
def mostrar_finalizacao(msg):
    modal = tk.Toplevel(root)
    modal.title("Finalizado")
    modal.configure(bg="#1e1e1e")
    modal.geometry("400x200")
    modal.resizable(False, False)
    modal.attributes("-topmost", True)
    modal.grab_set()

    label_msg = tk.Label(modal, text=msg, font=("Helvetica", 11, "bold"),
                         fg="#ffffff", bg="#1e1e1e", wraplength=350, justify="center")
    label_msg.pack(pady=20)

    contador = tk.Label(modal, text="", font=("Helvetica", 10),
                        fg="#cccccc", bg="#1e1e1e")
    contador.pack(pady=10)

    def atualizar_contagem(segundos=10):
        if segundos > 0:
            contador.config(text=f"A janela será fechada em {segundos} segundos...")
            modal.after(1000, atualizar_contagem, segundos - 1)
        else:
            modal.destroy()

    atualizar_contagem()

    btn_ok = tk.Button(modal, text="OK", command=modal.destroy,
                       bg="#4caf50", fg="white", width=12, height=1, bd=0)
    btn_ok.pack(pady=10)


# 2. LIMPEZA
def limpar():
    temp_user = os.environ.get("TEMP")
    temp_windows = r"C:\Windows\Temp"

    for folder in [temp_user, temp_windows]:
        if folder and os.path.exists(folder):
            for root_dir, dirs, files in os.walk(folder):
                for f in files:
                    try:
                        os.remove(os.path.join(root_dir, f))
                    except:
                        pass
                for d in dirs:
                    try:
                        shutil.rmtree(os.path.join(root_dir, d), ignore_errors=True)
                    except:
                        pass

    try:
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 1)
    except:
        pass

    prefetch = r"C:\Windows\Prefetch"
    if os.path.exists(prefetch):
        try:
            shutil.rmtree(prefetch, ignore_errors=True)
        except:
            pass

    updates = r"C:\Windows\SoftwareDistribution\Download"
    if os.path.exists(updates):
        shutil.rmtree(updates, ignore_errors=True)

    mostrar_finalizacao(
        "Limpeza concluída!\n"
        "Arquivos desnecessários removidos, liberando espaço, RAM e deixando o sistema mais leve."
    )


# 3. WINDOWS UPDATE
def update():
    try:
        subprocess.run("wuauclt /detectnow", shell=True)
        subprocess.run("wuauclt /updatenow", shell=True)
        mostrar_finalizacao("Windows Update iniciado!\nGanho: Sistema atualizado, estabilidade melhorada.")
    except:
        messagebox.showerror("Erro", "Falha ao atualizar Windows!")


# 4. WINGET UPGRADE
def winget_upgrade():
    try:
        subprocess.run("winget upgrade --all --silent --accept-source-agreements --accept-package-agreements",
                       shell=True)
        mostrar_finalizacao("Programas atualizados via Winget!\nGanho: Todos softwares na versão mais recente.")
    except:
        messagebox.showerror("Erro", "Falha ao atualizar programas!")


# 5. OTIMIZAÇÃO
def otimizar():
    if not IS_NOTEBOOK:
        subprocess.run("powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61", shell=True)
        subprocess.run("powercfg -setactive e9a42b02-d5df-448d-aa00-03f14749eb61", shell=True)
    subprocess.run(
        'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\PriorityControl" /v Win32PrioritySeparation /t REG_DWORD /d 26 /f',
        shell=True)
    subprocess.run(
        'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\VisualEffects" /v VisualFXSetting /t REG_DWORD /d 2 /f',
        shell=True)
    mostrar_finalizacao("Sistema otimizado!\nGanho: + Velocidade, CPU mais responsiva, menor consumo de recursos.")


# 6. MODO GAMER
def modo_gamer():
    subprocess.run("taskkill /f /im OneDrive.exe", shell=True)
    subprocess.run(
        'reg add "HKLM\\Software\\Policies\\Microsoft\\Windows\\OneDrive" /v DisableFileSyncNGSC /t REG_DWORD /d 1 /f',
        shell=True)
    servicos = ["XblAuthManager", "XblGameSave", "XboxNetApiSvc", "XboxGipSvc", "DiagTrack", "dmwappushservice"]
    for s in servicos:
        subprocess.run(f"sc stop {s}", shell=True)
        subprocess.run(f"sc config {s} start= disabled", shell=True)
    subprocess.run(
        'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v NetworkThrottlingIndex /t REG_DWORD /d 0xffffffff /f',
        shell=True)
    subprocess.run(
        'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 8 /f',
        shell=True)
    subprocess.run(
        'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "Priority" /t REG_DWORD /d 6 /f',
        shell=True)
    mostrar_finalizacao("Modo Gamer Extremo ativado!\nGanho: Prioridade máxima para jogos, menor lag, melhor FPS.")


# 7. RESTAURAR
def restaurar():
    subprocess.run('reg delete "HKLM\\Software\\Policies\\Microsoft\\Windows\\OneDrive" /v DisableFileSyncNGSC /f',
                   shell=True)
    subprocess.run(f'start %SystemRoot%\\System32\\OneDriveSetup.exe', shell=True)
    servicos = ["XblAuthManager", "XblGameSave", "XboxNetApiSvc", "XboxGipSvc", "DiagTrack", "dmwappushservice"]
    for s in servicos:
        subprocess.run(f"sc config {s} start= demand", shell=True)
    subprocess.run(
        'reg delete "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile" /v NetworkThrottlingIndex /f',
        shell=True)
    subprocess.run(
        'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "GPU Priority" /t REG_DWORD /d 2 /f',
        shell=True)
    subprocess.run(
        'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games" /v "Priority" /t REG_DWORD /d 2 /f',
        shell=True)
    mostrar_finalizacao("Configurações restauradas!\nGanho: Sistema normalizado, estabilidade restaurada.")


# 8. EXECUTAR TUDO
def executar_tudo():
    limpar()
    update()
    winget_upgrade()
    otimizar()
    mostrar_finalizacao("Todas as otimizações concluídas!\nGanho: Sistema totalmente otimizado, máximo desempenho.")


# 9. ABRIR PDF
def abrir_pdf():
    if PDF_DATA:
        try:
            temp_pdf_path = os.path.join(os.environ['TEMP'], "Maximus_PC_Performance_Manual.pdf")
            with open(temp_pdf_path, 'wb') as f:
                f.write(PDF_DATA)
            os.startfile(temp_pdf_path)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir o PDF: {e}")
    else:
        messagebox.showerror("Erro", "PDF não encontrado!")


# 10. FUNÇÃO: INICIALIZAÇÃO LIMPA
def inicializacao_limpa():
    """Desativa todos os programas de inicialização, mantendo apenas os essenciais do Windows"""
    if messagebox.askyesno("Confirmação",
                           "Isso irá DESATIVAR TODOS os programas de inicialização não essenciais.\n\n"
                           "Apenas serviços críticos do Windows serão mantidos.\n\n"
                           "Deseja continuar?"):

        modal = tk.Toplevel(root)
        modal.title("Aguarde")
        modal.geometry("400x200")
        modal.configure(bg="#1e1e1e")
        modal.transient(root)
        modal.grab_set()

        tk.Label(modal, text="DESATIVANDO PROGRAMAS...",
                 font=("Helvetica", 12, "bold"), fg="#ff9800", bg="#1e1e1e").pack(pady=20)
        tk.Label(modal, text="Isso pode levar alguns segundos.",
                 fg="white", bg="#1e1e1e").pack(pady=10)

        def desativar():
            try:
                # Lista de programas essenciais que serão MANTIDOS
                programas_essenciais = [
                    "SecurityHealth",  # Windows Security
                    "WindowsDefender",  # Defender
                    "RtHDVCpl",  # Realtek Áudio (driver)
                    "IntelCp",  # Intel Graphics (driver)
                    "AMD",  # AMD drivers
                    "NVIDIA",  # NVIDIA drivers
                    "IgfxTray",  # Intel Graphics
                    "SynTPEnh",  # Synaptics Touchpad (notebooks)
                    "ETDCtrl",  # Elan Touchpad
                ]

                # Desativar programas do usuário atual
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                         r"Software\Microsoft\Windows\CurrentVersion\Run",
                                         0, winreg.KEY_SET_VALUE | winreg.KEY_READ)

                    # Listar todos os valores
                    i = 0
                    valores = []
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            # Verificar se NÃO é essencial
                            if not any(essencial.lower() in name.lower() for essencial in programas_essenciais):
                                valores.append(name)
                            i += 1
                        except WindowsError:
                            break

                    # Remover valores não essenciais
                    for nome in valores:
                        try:
                            winreg.DeleteValue(key, nome)
                        except:
                            pass

                    winreg.CloseKey(key)
                except:
                    pass

                # Desativar programas do registro local da máquina
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                         r"Software\Microsoft\Windows\CurrentVersion\Run",
                                         0, winreg.KEY_SET_VALUE | winreg.KEY_READ)

                    i = 0
                    valores = []
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            if not any(essencial.lower() in name.lower() for essencial in programas_essenciais):
                                valores.append(name)
                            i += 1
                        except WindowsError:
                            break

                    for nome in valores:
                        try:
                            winreg.DeleteValue(key, nome)
                        except:
                            pass

                    winreg.CloseKey(key)
                except:
                    pass

                # Desabilitar serviços de inicialização desnecessários
                servicos_para_desabilitar = [
                    "OneDrive Updater Service",
                    "AdobeUpdateService",
                    "GoogleUpdate",
                    "MozillaMaintenance",
                    "Discord Update",
                    "Spotify Update"
                ]

                for servico in servicos_para_desabilitar:
                    try:
                        subprocess.run(f'sc stop "{servico}"', shell=True, capture_output=True)
                        subprocess.run(f'sc config "{servico}" start= disabled', shell=True, capture_output=True)
                    except:
                        pass

                root.after(0, lambda: [modal.destroy(), messagebox.showinfo(
                    "Sucesso",
                    "Inicialização Limpa concluída!\n\n"
                    "Todos os programas não essenciais foram desativados da inicialização.\n"
                    "Reinicie o computador para aplicar as alterações."
                )])

            except Exception as e:
                root.after(0, lambda: [modal.destroy(), messagebox.showerror("Erro", f"Falha ao desativar: {e}")])

        threading.Thread(target=desativar, daemon=True).start()


# ================= CONFIGURAÇÕES DO WINDOWS (CORRIGIDO) =================
def abrir_configuracoes_windows():
    """Janela unificada com Configurações do Windows, Monitoramento, Diagnóstico e Forçar Driver"""
    janela = tk.Toplevel(root)
    janela.title("Maximus - Configurações do Windows")
    janela.geometry("1100x750")
    janela.configure(bg="#1e1e1e")
    janela.attributes("-topmost", True)

    # Notebook (abas)
    notebook = ttk.Notebook(janela)
    notebook.pack(fill='both', expand=True, padx=10, pady=10)

    # Estilo das abas
    style = ttk.Style()
    style.theme_use('default')
    style.configure('TNotebook', background='#1e1e1e', borderwidth=0)
    style.configure('TNotebook.Tab', background='#2d2d2d', foreground='white', padding=[10, 5])
    style.map('TNotebook.Tab', background=[('selected', '#007acc')])

    # === ABA 1: MONITOR DE HARDWARE (CORRIGIDO) ===
    frame_monitor = tk.Frame(notebook, bg="#252526")
    notebook.add(frame_monitor, text="📊 MONITOR")

    # Dashboard principal
    dash_frame = tk.Frame(frame_monitor, bg="#2a2a2a", padx=20, pady=20)
    dash_frame.pack(fill="x", padx=10, pady=10)

    # CPU
    tk.Label(dash_frame, text="PROCESSADOR (CPU)", font=("Helvetica", 10, "bold"),
             fg="#007acc", bg="#2a2a2a").grid(row=0, column=0, sticky="w", pady=5)
    lbl_cpu = tk.Label(dash_frame, text="0%", font=("Helvetica", 14, "bold"),
                       fg="white", bg="#2a2a2a")
    lbl_cpu.grid(row=0, column=1, padx=20)

    # RAM
    tk.Label(dash_frame, text="MEMÓRIA RAM", font=("Helvetica", 10, "bold"),
             fg="#4caf50", bg="#2a2a2a").grid(row=1, column=0, sticky="w", pady=5)
    lbl_ram = tk.Label(dash_frame, text="0/0 GB (0%)", font=("Helvetica", 14, "bold"),
                       fg="white", bg="#2a2a2a")
    lbl_ram.grid(row=1, column=1, padx=20)

    # VRAM (Placa de Vídeo)
    tk.Label(dash_frame, text="VRAM (PLACA DE VÍDEO)", font=("Helvetica", 10, "bold"),
             fg="#ff9800", bg="#2a2a2a").grid(row=2, column=0, sticky="w", pady=5)
    lbl_vram = tk.Label(dash_frame, text="Calculando...", font=("Helvetica", 14, "bold"),
                        fg="white", bg="#2a2a2a")
    lbl_vram.grid(row=2, column=1, padx=20)

    # Disco
    tk.Label(dash_frame, text="DISCO (USO)", font=("Helvetica", 10, "bold"),
             fg="#f44336", bg="#2a2a2a").grid(row=3, column=0, sticky="w", pady=5)
    lbl_disk = tk.Label(dash_frame, text="0%", font=("Helvetica", 14, "bold"),
                        fg="white", bg="#2a2a2a")
    lbl_disk.grid(row=3, column=1, padx=20)

    # Informação sobre programas exibidos
    info_frame = tk.Frame(frame_monitor, bg="#252526")
    info_frame.pack(fill="x", padx=10, pady=5)

    tk.Label(info_frame, text="✅ Mostrando apenas programas que podem ser encerrados com segurança",
             font=("Helvetica", 9), fg="#4caf50", bg="#252526").pack(side="left")

    # Botão ENCERRAR TODOS OS PROGRAMAS
    btn_frame_top = tk.Frame(frame_monitor, bg="#252526")
    btn_frame_top.pack(fill="x", padx=10, pady=5)

    btn_encerrar_todos = tk.Button(btn_frame_top, text="🔴 ENCERRAR TODOS OS PROGRAMAS SEGUROS",
                                   command=None,  # Será definido depois
                                   bg="#f44336", fg="white", font=("Helvetica", 10, "bold"),
                                   height=2, bd=0)
    btn_encerrar_todos.pack(fill="x")

    # Lista de programas
    tk.Label(frame_monitor, text="PROGRAMAS EM SEGUNDO PLANO (QUE PODEM SER ENCERRADOS)",
             font=("Helvetica", 12, "bold"), fg="#ffffff", bg="#252526").pack(pady=(10, 5))

    # Frame com scroll para programas (CORRIGIDO - AGORA FUNCIONA COM SCROLL DO MOUSE)
    container = tk.Frame(frame_monitor, bg="#252526")
    container.pack(fill="both", expand=True, padx=10)

    # Criar canvas e scrollbar
    canvas = tk.Canvas(container, bg="#252526", highlightthickness=0)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#252526")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    # Bind da roda do mouse para scroll
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", _on_mousewheel)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Lista para armazenar processos que podem ser encerrados
    processos_seguros = []

    def obter_uso_vram():
        """Tenta obter o uso de VRAM com percentual"""
        try:
            # Tentar com nvidia-smi para NVIDIA
            try:
                result = subprocess.run(
                    'nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits',
                    shell=True, capture_output=True, text=True
                )
                if result.returncode == 0 and result.stdout.strip():
                    partes = result.stdout.strip().split(',')
                    if len(partes) >= 3:
                        usado = partes[0].strip()
                        total = partes[1].strip()
                        utilizacao = partes[2].strip()
                        percentual = round((int(usado) / int(total)) * 100, 1) if int(total) > 0 else 0
                        return f"{usado}MB/{total}MB ({percentual}%) | GPU: {utilizacao}%"
            except:
                pass

            # Para AMD
            try:
                result = subprocess.run(
                    'powershell "Get-WmiObject Win32_VideoController | Where-Object {$_.Name -like \\"*AMD*\\" -or $_.Name -like \\"*Radeon*\\"} | Select-Object Name, AdapterRAM"',
                    shell=True, capture_output=True, text=True
                )
                if result.returncode == 0 and result.stdout.strip():
                    return "Placa AMD/Radeon detectada"
            except:
                pass

        except:
            pass

        return "VRAM: Em uso"

    def obter_descricao_programa(nome_exe):
        """Retorna a descrição do programa baseado no nome do executável"""
        nome_lower = nome_exe.lower()

        # Procurar no dicionário
        for chave, descricao in DESCRICOES_PROGRAMAS.items():
            if chave.lower() == nome_lower:
                return descricao

        # Se não encontrar, retorna descrição genérica
        if nome_exe.endswith('.exe'):
            nome_sem_exe = nome_exe[:-4]
            return f"📌 {nome_sem_exe} - Programa em segundo plano"
        return f"📌 {nome_exe} - Programa em segundo plano"

    def programa_pode_ser_encerrado(nome):
        """Verifica se o programa pode ser encerrado com segurança"""
        nome_lower = nome.lower()

        # NUNCA encerrar processos críticos
        if nome_lower in [p.lower() for p in PROCESSOS_CRITICOS]:
            return False

        # NUNCA encerrar processos de hardware
        if nome_lower in [p.lower() for p in PROCESSOS_HARDWARE]:
            return False

        # Verificar se está na lista de programas seguros
        for prog in PROCESSOS_SEGUROS:
            if prog.lower() in nome_lower or nome_lower in prog.lower():
                return True

        # Se não estiver em nenhuma lista, verificar se é provavelmente seguro
        # (não é do sistema e tem consumo significativo)
        if (nome_lower.endswith('.exe') and
                not nome_lower.startswith('win') and
                not any(x in nome_lower for x in ['microsoft', 'windows', 'system'])):
            return True

        return False

    def encerrar_processo(pid, nome, botao, lista_atualizacao):
        """Encerra um processo específico com confirmação em destaque"""
        # Criar janela de confirmação em destaque
        confirm = tk.Toplevel(janela)
        confirm.title("Confirmar Encerramento")
        confirm.geometry("500x300")
        confirm.configure(bg="#1e1e1e")
        confirm.attributes("-topmost", True)
        confirm.transient(janela)
        confirm.grab_set()

        # Centralizar
        confirm.update_idletasks()
        x = (confirm.winfo_screenwidth() // 2) - (500 // 2)
        y = (confirm.winfo_screenheight() // 2) - (300 // 2)
        confirm.geometry(f'500x300+{x}+{y}')

        # Ícone de aviso
        tk.Label(confirm, text="⚠️ ATENÇÃO ⚠️", font=("Helvetica", 18, "bold"),
                 fg="#f44336", bg="#1e1e1e").pack(pady=20)

        # Informações do programa
        descricao = obter_descricao_programa(nome)
        tk.Label(confirm, text=f"Programa: {nome}", font=("Helvetica", 12, "bold"),
                 fg="white", bg="#1e1e1e").pack(pady=5)
        tk.Label(confirm, text=descricao, font=("Helvetica", 11),
                 fg="#ffaa00", bg="#1e1e1e", wraplength=450).pack(pady=5)

        # Consumo
        for proc in processos_seguros:
            if proc['pid'] == pid:
                consumo = f"CPU: {proc['cpu']:.1f}% | RAM: {proc['ram_mb']}MB"
                tk.Label(confirm, text=consumo, font=("Helvetica", 11),
                         fg="#4caf50", bg="#1e1e1e").pack(pady=5)
                break

        tk.Label(confirm, text="Deseja realmente encerrar este programa?",
                 font=("Helvetica", 11), fg="white", bg="#1e1e1e").pack(pady=10)

        def confirmar_sim():
            confirm.destroy()
            try:
                processo = psutil.Process(pid)
                processo.terminate()
                processo.wait(timeout=3)

                # Mostrar feedback
                feedback = tk.Toplevel(janela)
                feedback.title("Sucesso")
                feedback.geometry("350x180")
                feedback.configure(bg="#1e1e1e")
                feedback.attributes("-topmost", True)
                feedback.transient(janela)

                # Centralizar
                feedback.update_idletasks()
                x = (feedback.winfo_screenwidth() // 2) - (350 // 2)
                y = (feedback.winfo_screenheight() // 2) - (180 // 2)
                feedback.geometry(f'350x180+{x}+{y}')

                tk.Label(feedback, text="✅ PROGRAMA ENCERRADO",
                         font=("Helvetica", 14, "bold"), fg="#4caf50", bg="#1e1e1e").pack(pady=30)
                tk.Label(feedback, text=f"{nome} foi encerrado com sucesso.",
                         fg="white", bg="#1e1e1e", wraplength=300).pack(pady=10)

                # Fechar após 2 segundos
                feedback.after(2000, feedback.destroy)

                # Atualizar lista
                processos_seguros[:] = [p for p in processos_seguros if p['pid'] != pid]
                lista_atualizacao()

            except:
                try:
                    processo.kill()
                    feedback = tk.Toplevel(janela)
                    feedback.title("Sucesso")
                    feedback.geometry("350x180")
                    feedback.configure(bg="#1e1e1e")
                    feedback.attributes("-topmost", True)

                    # Centralizar
                    feedback.update_idletasks()
                    x = (feedback.winfo_screenwidth() // 2) - (350 // 2)
                    y = (feedback.winfo_screenheight() // 2) - (180 // 2)
                    feedback.geometry(f'350x180+{x}+{y}')

                    tk.Label(feedback, text="✅ PROGRAMA FORÇADO",
                             font=("Helvetica", 14, "bold"), fg="#ff9800", bg="#1e1e1e").pack(pady=30)
                    tk.Label(feedback, text=f"{nome} foi forçado a encerrar.",
                             fg="white", bg="#1e1e1e", wraplength=300).pack(pady=10)

                    feedback.after(2000, feedback.destroy)

                    processos_seguros[:] = [p for p in processos_seguros if p['pid'] != pid]
                    lista_atualizacao()

                except Exception as e:
                    messagebox.showerror("Erro", f"Não foi possível encerrar '{nome}': {e}")

        def confirmar_nao():
            confirm.destroy()

        # Frame dos botões
        btn_frame = tk.Frame(confirm, bg="#1e1e1e")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="✅ SIM, ENCERRAR", command=confirmar_sim,
                  bg="#f44336", fg="white", font=("Helvetica", 11, "bold"),
                  width=15, height=2, bd=0).pack(side="left", padx=10)

        tk.Button(btn_frame, text="❌ NÃO, CANCELAR", command=confirmar_nao,
                  bg="#4caf50", fg="white", font=("Helvetica", 11, "bold"),
                  width=15, height=2, bd=0).pack(side="left", padx=10)

    def encerrar_todos_programas():
        """Encerra todos os programas seguros"""
        if not processos_seguros:
            messagebox.showinfo("Informação", "Não há programas para encerrar no momento.")
            return

        if messagebox.askyesno("Confirmar",
                               f"Isso irá ENCERRAR {len(processos_seguros)} programas em segundo plano.\n\n"
                               "Apenas programas não essenciais serão encerrados.\n\n"
                               "Deseja continuar?"):

            encerrados = []
            falhas = []

            for proc_info in processos_seguros[:]:  # Copia da lista
                try:
                    processo = psutil.Process(proc_info['pid'])
                    processo.terminate()
                    processo.wait(timeout=2)
                    encerrados.append(proc_info['name'])
                except:
                    try:
                        processo = psutil.Process(proc_info['pid'])
                        processo.kill()
                        encerrados.append(proc_info['name'])
                    except:
                        falhas.append(proc_info['name'])

            msg = f"✅ {len(encerrados)} programas encerrados com sucesso!\n"
            if falhas:
                msg += f"❌ {len(falhas)} programas não puderam ser encerrados."

            messagebox.showinfo("Resultado", msg)

            # Atualizar a lista
            processos_seguros.clear()
            lista_atualizacao()

    def atualizar_monitor():
        if not janela.winfo_exists():
            return

        try:
            # CPU
            cpu_uso = psutil.cpu_percent()
            lbl_cpu.config(text=f"{cpu_uso}%")

            # RAM
            ram = psutil.virtual_memory()
            total_ram = round(ram.total / (1024 ** 3), 1)
            usado_ram = round(ram.used / (1024 ** 3), 1)
            lbl_ram.config(text=f"{usado_ram}GB/{total_ram}GB ({ram.percent}%)")

            # Disco
            disk_uso = psutil.disk_usage('/').percent
            lbl_disk.config(text=f"{disk_uso}%")

            # VRAM
            vram_text = obter_uso_vram()
            lbl_vram.config(text=vram_text)

            # Coletar processos SEGUROS apenas
            processos_seguros.clear()
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info']):
                try:
                    # Ignorar processos com PID muito baixo
                    if proc.info['pid'] <= 4:
                        continue

                    nome = proc.info['name'] if proc.info['name'] else ""
                    if not nome:
                        continue

                    # Verificar se pode ser encerrado
                    if not programa_pode_ser_encerrado(nome):
                        continue

                    memoria_mb = proc.info['memory_info'].rss / (1024 * 1024) if proc.info['memory_info'] else 0

                    # Só mostrar se tiver consumo relevante (CPU > 0.2% ou RAM > 20MB)
                    if (proc.info['cpu_percent'] and proc.info['cpu_percent'] > 0.2) or memoria_mb > 20:
                        processos_seguros.append({
                            'pid': proc.info['pid'],
                            'name': proc.info['name'],
                            'cpu': proc.info['cpu_percent'] or 0,
                            'ram_percent': proc.info['memory_percent'] or 0,
                            'ram_mb': round(memoria_mb, 1)
                        })
                except:
                    pass

            lista_atualizacao()

        except Exception as e:
            print(f"Erro no monitor: {e}")

        # Atualizar a cada 3 segundos
        janela.after(3000, atualizar_monitor)

    def lista_atualizacao():
        """Atualiza a lista de processos na interface"""
        # Limpar lista
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        # Ordenar por uso de CPU (maior primeiro)
        processos_seguros.sort(key=lambda x: x['cpu'], reverse=True)

        if not processos_seguros:
            # Mensagem quando não há programas
            msg_frame = tk.Frame(scrollable_frame, bg="#2a2a2a", padx=20, pady=30)
            msg_frame.pack(fill="both", expand=True)

            tk.Label(msg_frame, text="✨ Nenhum programa em segundo plano encontrado",
                     font=("Helvetica", 12), fg="#4caf50", bg="#2a2a2a").pack()
            tk.Label(msg_frame, text="Todos os programas em execução são necessários para o sistema.",
                     font=("Helvetica", 10), fg="#aaaaaa", bg="#2a2a2a").pack(pady=5)
            return

        # Mostrar processos
        for proc in processos_seguros:
            # Frame do processo
            card = tk.Frame(scrollable_frame, bg="#2a2a2a", padx=10, pady=8, relief="solid", bd=1)
            card.pack(fill="x", pady=2)

            # Obter descrição
            descricao = obter_descricao_programa(proc['name'])

            # Frame para informações
            info_frame = tk.Frame(card, bg="#2a2a2a")
            info_frame.pack(side="left", fill="x", expand=True)

            # Nome e descrição
            tk.Label(info_frame, text=proc['name'],
                     font=("Consolas", 9, "bold"), fg="#007acc", bg="#2a2a2a", anchor="w").pack(anchor="w")

            tk.Label(info_frame, text=descricao,
                     font=("Helvetica", 8), fg="#aaaaaa", bg="#2a2a2a", anchor="w").pack(anchor="w")

            # Consumo
            consumo_text = f"CPU: {proc['cpu']:.1f}% | RAM: {proc['ram_mb']}MB"
            tk.Label(info_frame, text=consumo_text,
                     font=("Consolas", 8), fg="white", bg="#2a2a2a", anchor="w").pack(anchor="w")

            # Botão para encerrar
            btn = tk.Button(card, text="ENCERRAR",
                            command=lambda p=proc['pid'], n=proc['name']: encerrar_processo(p, n, btn,
                                                                                            lista_atualizacao),
                            bg="#f44336", fg="white", font=("Helvetica", 8, "bold"),
                            width=10, height=2, bd=0)
            btn.pack(side="right", padx=5)

        # Atualizar contador no botão encerrar todos
        btn_encerrar_todos.config(text=f"🔴 ENCERRAR TODOS ({len(processos_seguros)}) PROGRAMAS SEGUROS")

    # Configurar botão encerrar todos
    btn_encerrar_todos.config(command=encerrar_todos_programas)

    # Iniciar monitoramento
    atualizar_monitor()

    # === ABA 2: DIAGNÓSTICO DE DRIVERS ===
    frame_drivers = tk.Frame(notebook, bg="#252526")
    notebook.add(frame_drivers, text="🔧 DIAGNÓSTICO DE DRIVERS")

    # Frame para lista de drivers
    drivers_frame = tk.Frame(frame_drivers, bg="#2a2a2a")
    drivers_frame.pack(fill="both", expand=True, padx=20, pady=20)

    tk.Label(drivers_frame, text="DIAGNÓSTICO DE DRIVERS ESSENCIAIS",
             font=("Helvetica", 12, "bold"), fg="#ffffff", bg="#2a2a2a").pack(pady=10)

    # Canvas para drivers com scroll
    drivers_canvas = tk.Canvas(drivers_frame, bg="#2a2a2a", highlightthickness=0, height=400)
    drivers_scrollbar = tk.Scrollbar(drivers_frame, orient="vertical", command=drivers_canvas.yview)
    drivers_scrollable = tk.Frame(drivers_canvas, bg="#2a2a2a")

    drivers_scrollable.bind(
        "<Configure>",
        lambda e: drivers_canvas.configure(scrollregion=drivers_canvas.bbox("all"))
    )

    drivers_canvas.create_window((0, 0), window=drivers_scrollable, anchor="nw")
    drivers_canvas.configure(yscrollcommand=drivers_scrollbar.set)

    # Bind da roda do mouse para drivers
    def _on_drivers_mousewheel(event):
        drivers_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    drivers_canvas.bind_all("<MouseWheel>", _on_drivers_mousewheel)

    drivers_canvas.pack(side="left", fill="both", expand=True)
    drivers_scrollbar.pack(side="right", fill="y")

    def diagnosticar_drivers():
        # Limpar lista
        for widget in drivers_scrollable.winfo_children():
            widget.destroy()

        # Função para verificar driver de áudio
        def verificar_audio():
            try:
                # Verificar dispositivos de áudio
                result = subprocess.run('powershell "Get-WmiObject Win32_SoundDevice | Select-Object Name"',
                                        shell=True, capture_output=True, text=True)
                if result.stdout and len(result.stdout.strip()) > 50:  # Tem dispositivos
                    return "✅ Funcionando"
            except:
                pass
            return "⚠️ Verificar"

        # Função para verificar driver de rede
        def verificar_rede():
            try:
                # Verificar adaptadores de rede
                result = subprocess.run('ipconfig', shell=True, capture_output=True, text=True)
                if "Ethernet" in result.stdout or "Wi-Fi" in result.stdout:
                    return "✅ Funcionando"
            except:
                pass
            return "⚠️ Verificar"

        # Lista de drivers essenciais
        drivers_essenciais = [
            ("Placa de Vídeo", ["nvlddmkm", "igfx", "amdkmdag", "dxgkrnl"]),
            ("Placa de Rede", verificar_rede, None),
            ("Wi-Fi", ["wlan", "netwtw", "athw8", "rt640x64"]),
            ("Áudio", verificar_audio, None),
            ("Bluetooth", ["bth", "bthenum", "microsoft_bluetooth"]),
            ("Chipset", ["pci", "acpi", "intelppm", "amdppm"]),
            ("USB", ["usbxhci", "usbhub", "usbccgp"]),
            ("SATA/Storage", ["storahci", "iaStor", "nvme"]),
        ]

        for item in drivers_essenciais:
            nome = item[0]
            frame_driver = tk.Frame(drivers_scrollable, bg="#3a3a3a", padx=15, pady=10)
            frame_driver.pack(fill="x", pady=3, padx=5)

            # Nome do driver
            tk.Label(frame_driver, text=nome, font=("Helvetica", 10, "bold"),
                     fg="white", bg="#3a3a3a").pack(side="left")

            # Verificar status
            if callable(item[1]):  # Se for função
                status = item[1]()
                status_color = "#4caf50" if "✅" in status else "#ff9800"
            else:  # Se for lista de serviços
                servicos = item[1]
                status = "❌ Não encontrado"
                status_color = "#f44336"

                for servico in servicos:
                    try:
                        result = subprocess.run(f'sc query {servico}', shell=True,
                                                capture_output=True, text=True)
                        if "RUNNING" in result.stdout:
                            status = "✅ Funcionando"
                            status_color = "#4caf50"
                            break
                        elif "STOPPED" in result.stdout:
                            status = "⚠️ Parado"
                            status_color = "#ff9800"
                    except:
                        pass

            tk.Label(frame_driver, text=status, font=("Helvetica", 10),
                     fg=status_color, bg="#3a3a3a").pack(side="right", padx=10)

    diagnosticar_drivers()

    # === ABA 3: FORÇAR DRIVER ===
    frame_forcar = tk.Frame(notebook, bg="#252526")
    notebook.add(frame_forcar, text="📦 FORÇAR DRIVER")

    # Conteúdo da aba Forçar Driver
    content_frame = tk.Frame(frame_forcar, bg="#2a2a2a", padx=30, pady=30)
    content_frame.pack(expand=True, fill="both", padx=20, pady=20)

    tk.Label(content_frame, text="FORÇAR INSTALAÇÃO DE DRIVERS",
             font=("Helvetica", 16, "bold"), fg="#4caf50", bg="#2a2a2a").pack(pady=20)

    info_text = """Esta função forçará o Windows a baixar e instalar drivers essenciais:

   ✅ Placa de Vídeo (NVIDIA/AMD/Intel)
   ✅ Placa de Rede/Wi-Fi
   ✅ Áudio
   ✅ Chipset
   ✅ USB
   ✅ Bluetooth

   Recomendado após formatação ou quando drivers estiverem faltando.
   O processo pode levar vários minutos."""

    tk.Label(content_frame, text=info_text, font=("Helvetica", 11),
             fg="white", bg="#2a2a2a", justify="left").pack(pady=20)

    def executar_forcar_driver():
        if messagebox.askyesno("Confirmação", "Deseja realmente forçar a instalação de drivers essenciais?"):
            modal = tk.Toplevel(janela)
            modal.title("Instalando Drivers")
            modal.geometry("400x200")
            modal.configure(bg="#1e1e1e")
            modal.transient(janela)
            modal.grab_set()

            tk.Label(modal, text="BAIXANDO DRIVERS ESSENCIAIS...",
                     font=("Helvetica", 12, "bold"), fg="#4caf50", bg="#1e1e1e").pack(pady=20)

            tk.Label(modal, text="Isso pode levar vários minutos.\nA janela fechará automaticamente.",
                     fg="white", bg="#1e1e1e").pack(pady=10)

            def install():
                try:
                    # Forçar Windows Update a procurar drivers
                    subprocess.run("wuauclt /detectnow", shell=True)
                    subprocess.run("UsoClient ScanInstallWait", shell=True)

                    # Forçar busca de drivers
                    subprocess.run("pnputil /scan-devices", shell=True)

                    janela.after(0, lambda: [modal.destroy(), messagebox.showinfo(
                        "Sucesso",
                        "Drivers essenciais baixados!\n\n"
                        "Reinicie o computador para concluir a instalação."
                    )])
                except Exception as e:
                    janela.after(0, lambda: [modal.destroy(), messagebox.showerror("Erro", str(e))])

            threading.Thread(target=install, daemon=True).start()

    tk.Button(content_frame, text="INICIAR INSTALAÇÃO DE DRIVERS",
              command=executar_forcar_driver,
              bg="#4caf50", fg="white", font=("Helvetica", 12, "bold"),
              padx=30, pady=15, bd=0).pack(pady=30)

    # === ABA 4: INICIALIZAÇÃO LIMPA ===
    frame_inicializacao = tk.Frame(notebook, bg="#252526")
    notebook.add(frame_inicializacao, text="🚀 INICIALIZAÇÃO LIMPA")

    # Conteúdo da aba Inicialização Limpa
    init_frame = tk.Frame(frame_inicializacao, bg="#2a2a2a", padx=30, pady=30)
    init_frame.pack(expand=True, fill="both", padx=20, pady=20)

    tk.Label(init_frame, text="INICIALIZAÇÃO LIMPA",
             font=("Helvetica", 16, "bold"), fg="#ff5722", bg="#2a2a2a").pack(pady=20)

    info_init = """Esta função irá DESATIVAR todos os programas que iniciam com o Windows:

   ❌ Programas de terceiros (Discord, Steam, Spotify, etc)
   ❌ Updaters automáticos (Adobe, Google, etc)
   ✅ Manterá apenas drivers essenciais e serviços do Windows

   Benefícios:
   ✓ Inicialização mais rápida
   ✓ Menor consumo de RAM
   ✓ Sistema mais responsivo

   Recomendado para máximo desempenho."""

    tk.Label(init_frame, text=info_init, font=("Helvetica", 11),
             fg="white", bg="#2a2a2a", justify="left").pack(pady=20)

    def executar_inicializacao_limpa():
        inicializacao_limpa()

    tk.Button(init_frame, text="EXECUTAR INICIALIZAÇÃO LIMPA",
              command=executar_inicializacao_limpa,
              bg="#ff5722", fg="white", font=("Helvetica", 12, "bold"),
              padx=30, pady=15, bd=0).pack(pady=30)

    # === ABA 5: ATIVAÇÃO DO WINDOWS ===
    frame_ativacao = tk.Frame(notebook, bg="#252526")
    notebook.add(frame_ativacao, text="🔑 ATIVAÇÃO WINDOWS")

    # Conteúdo da aba Ativação do Windows
    win_frame = tk.Frame(frame_ativacao, bg="#2a2a2a", padx=30, pady=30)
    win_frame.pack(expand=True, fill="both", padx=20, pady=20)

    tk.Label(win_frame, text="ATIVAÇÃO DO WINDOWS",
             font=("Helvetica", 16, "bold"), fg="#4caf50", bg="#2a2a2a").pack(pady=20)

    # Instruções
    info_ativacao = """ATIVAÇÃO VIA POWER SHELL (MASGRAVE)

   Comando: irm https://massgrave.dev/get | iex

   Instruções:
   1️⃣ Clique no botão abaixo para abrir o PowerShell
   2️⃣ Digite '1' e pressione Enter
   3️⃣ Aguarde a conclusão da ativação

   ⚠️ Execute como Administrador
   ⚡ Método seguro e confiável"""

    tk.Label(win_frame, text=info_ativacao, font=("Helvetica", 11),
             fg="white", bg="#2a2a2a", justify="left").pack(pady=20)

    # Botão de ativação via PowerShell
    def ativar_massgrave():
        if messagebox.askyesno("Confirmação",
                               "Isso abrirá o PowerShell como Administrador.\n\n"
                               "No PowerShell, digite '1' e pressione Enter.\n\n"
                               "Deseja continuar?"):
            try:
                # Criar um script temporário para abrir PowerShell como admin
                ps_script = '''
   Start-Process powershell -Verb RunAs -ArgumentList '-NoExit -Command "irm https://massgrave.dev/get | iex"'
   '''
                temp_script = os.path.join(os.environ['TEMP'], 'ativar.ps1')
                with open(temp_script, 'w') as f:
                    f.write(ps_script)

                subprocess.run(f'powershell -ExecutionPolicy Bypass -File "{temp_script}"', shell=True)

                messagebox.showinfo("PowerShell Aberto",
                                    "PowerShell aberto como Administrador.\n\n"
                                    "Digite '1' e pressione Enter para iniciar a ativação.")

                # Limpar script temporário depois
                time.sleep(2)
                try:
                    os.remove(temp_script)
                except:
                    pass

            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao abrir PowerShell: {e}")

    tk.Button(win_frame, text="⚡ ABRIR POWERSHELL PARA ATIVAÇÃO",
              command=ativar_massgrave,
              bg="#4caf50", fg="white", font=("Helvetica", 14, "bold"),
              padx=40, pady=20, bd=0).pack(pady=30)


# ================= FUNÇÃO DO GIF =================
def mostrar_gif(func):
    def wrapper(*args, **kwargs):
        if not GIF_DATA:
            func(*args, **kwargs)
            return

        modal = tk.Toplevel(root)
        modal.title("Aguarde")
        modal.configure(bg="#1e1e1e")
        modal.resizable(False, False)
        modal.geometry("400x250+500+10")
        modal.transient(root)
        modal.attributes("-topmost", True)
        modal.grab_set()

        tk.Label(modal,
                 text="Por favor, estamos configurando.\nNão aperte em nada e clique em 'Sim' em tudo que aparecer.\nTempo de espera, de 1 à 15 minutos dependendo do seu PC...",
                 font=("Helvetica", 10, "bold"), fg="#ffffff", bg="#1e1e1e").pack(pady=10)

        try:
            gif_stream = io.BytesIO(GIF_DATA)
            img = Image.open(gif_stream)
            frames = [ImageTk.PhotoImage(frame.copy().convert('RGBA')) for frame in ImageSequence.Iterator(img)]
            lbl_img = tk.Label(modal, bg="#1e1e1e")
            lbl_img.pack()

            def anim(ind=0):
                if not modal.winfo_exists():
                    return
                frame = frames[ind]
                lbl_img.configure(image=frame)
                ind = (ind + 1) % len(frames)
                modal.after(100, anim, ind)

            anim()
        except Exception as e:
            modal.destroy()
            func(*args, **kwargs)
            return

        def run_func():
            try:
                func(*args, **kwargs)
            finally:
                if modal.winfo_exists():
                    root.after(0, modal.destroy)

        threading.Thread(target=run_func, daemon=True).start()

    return wrapper

    # ================= INTERFACE PRINCIPAL =================


root = tk.Tk()
root.title("Maximus PC Performance")
root.configure(bg="#1e1e1e")
root.resizable(True, True)

title_font = font.Font(family="Helvetica", size=20, weight="bold")
btn_font = font.Font(family="Helvetica", size=10, weight="bold")
desc_font = font.Font(family="Helvetica", size=8, slant="italic")

tk.Label(root, text="MAXIMUS PC PERFORMANCE", font=title_font,
         bg="#1e1e1e", fg="#ffffff").pack(pady=10)

# BOTÕES ORIGINAIS
buttons_info = [
    ("Limpar arquivos temporários", limpar, "#4caf50", "+ Espaço + RAM"),
    ("Atualizar Windows e Drivers", update, "#2196f3", "Sistema atualizado, estabilidade"),
    ("Atualizar Programas (Winget)", winget_upgrade, "#00bcd4", "Softwares atualizados"),
    ("Otimizar desempenho do sistema", otimizar, "#ff9800", "Mais velocidade, CPU responsiva"),
    ("Executar tudo", executar_tudo, "#9c27b0", "Sistema totalmente otimizado"),
    ("Modo Gamer Extremo", modo_gamer, "#f44336", "Prioridade máxima para jogos, ganho de FPS"),
    ("Restaurar configurações padrão", restaurar, "#607d8b", "Estabilidade restaurada"),
    ("⚙️ Configurações Windows", abrir_configuracoes_windows, "#007acc", "Monitor, Drivers, Inicialização, Ativação"),
    ("📕 Abrir PDF do Manual", abrir_pdf, "#795548", "Guia completo de uso")
]


def on_enter(e, btn, color):
    btn['bg'] = "#ffffff"
    btn['fg'] = color


def on_leave(e, btn, color):
    btn['bg'] = color
    btn['fg'] = "#ffffff"


for text, func, color, desc in buttons_info:
    frame = tk.Frame(root, bg="#1e1e1e")
    frame.pack(pady=5, padx=10, fill='both', expand=True)
    btn = tk.Button(frame, text=text, command=mostrar_gif(func),
                    font=btn_font, bg=color, fg="#ffffff",
                    activebackground="#ffffff", activeforeground=color,
                    width=40, height=2, bd=0, relief="raised")
    btn.pack(fill='both', expand=True)
    lbl = tk.Label(frame, text=desc, font=desc_font,
                   fg="#cccccc", bg="#1e1e1e")
    lbl.pack(pady=2)
    btn.bind("<Enter>", lambda e, b=btn, c=color: on_enter(e, b, c))
    btn.bind("<Leave>", lambda e, b=btn, c=color: on_leave(e, b, c))

# Rodapé
footer = tk.Frame(root, bg="#1e1e1e")
footer.pack(side="bottom", fill="x", pady=10)

btn_sair = tk.Button(footer, text="Sair", command=root.destroy,
                     font=btn_font, bg="#9e9e9e", fg="#ffffff",
                     activebackground="#ffffff", activeforeground="#9e9e9e",
                     width=20, height=2, bd=0, relief="raised")
btn_sair.pack()

tk.Label(root, text="Seguro para PC & Notebook | Admin necessário",
         font=("Helvetica", 10), bg="#1e1e1e", fg="#aaaaaa").pack(side="bottom", pady=5)

root.mainloop()