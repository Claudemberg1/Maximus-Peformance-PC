# ================= MONITORAR =================
def get_processos_pesados():
    lista = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
        try:
            cpu = proc.info['cpu_percent']
            ram = proc.info['memory_info'].rss / 1024 / 1024
            if ram > 150 or cpu > 5:
                lista.append({
                    "pid": proc.info['pid'],
                    "nome": proc.info['name'],
                    "cpu": cpu,
                    "ram": round(ram, 1)
                })
        except:
            pass
    return sorted(lista, key=lambda x: x['ram'], reverse=True)


def matar_processo(pid):
    try:
        p = psutil.Process(pid)
        p.terminate()
        p.wait(2)
    except:
        try:
            p.kill()
        except:
            pass


def abrir_monitor():
    janela = tk.Toplevel(root)
    janela.title("Monitor de Processos")
    janela.geometry("600x500")
    janela.configure(bg="#1e1e1e")

    frame = tk.Frame(janela, bg="#1e1e1e")
    frame.pack(fill="both", expand=True)

    def atualizar():
        for w in frame.winfo_children():
            w.destroy()

        for proc in get_processos_pesados():
            card = tk.Frame(frame, bg="#2a2a2a", padx=10, pady=10)
            card.pack(fill="x", pady=5, padx=5)

            txt = f"{proc['nome']} | CPU: {proc['cpu']}% | RAM: {proc['ram']} MB"
            tk.Label(card, text=txt, fg="white", bg="#2a2a2a").pack(side="left")

            tk.Button(
                card,
                text="Parar",
                command=lambda p=proc['pid']: matar_processo(p),
                bg="#f44336",
                fg="white"
            ).pack(side="right")

    def parar_todos():
        for proc in get_processos_pesados():
            matar_processo(proc['pid'])
        atualizar()

    atualizar()

    tk.Button(janela, text="Atualizar", command=atualizar).pack(pady=5)
    tk.Button(janela, text="Parar Todos", command=parar_todos, bg="#ff0000", fg="white").pack(pady=5)


# ================= CONFIGURAÇÕES =================
def abrir_config_windows():
    subprocess.run("start ms-settings:", shell=True)


def inicializacao_limpa():
    if messagebox.askyesno("Aviso", "Deseja abrir inicialização?"):
        subprocess.run("msconfig", shell=True)


def atualizar_drivers():
    subprocess.run("start ms-settings:windowsupdate", shell=True)


def diagnostico_drivers():
    try:
        output = subprocess.check_output("wmic path win32_pnpentity get name, status", shell=True)
        texto = output.decode(errors="ignore")

        if "Error" in texto or "Unknown" in texto:
            messagebox.showwarning("Driver", "Problemas encontrados")
            subprocess.run("devmgmt.msc", shell=True)
        else:
            messagebox.showinfo("Drivers", "Tudo OK")
    except:
        messagebox.showerror("Erro", "Falha ao verificar drivers")


def abrir_ativador():
    webbrowser.open("https://massgrave.dev/")