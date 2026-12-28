#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orion Video Converter — melhora de vídeo com IA, 100% local (Windows).
Upscale quadro a quadro (Real-ESRGAN ncnn/Vulkan), denoise, nitidez,
HDR simulado (pretos profundos/contraste/cor), FPS opcional (RIFE ncnn).
Sem telemetria, sem upload, sem limite de lote. Originais intactos.
"""
import argparse, base64, hashlib, json, os, platform, re, shutil, subprocess
import sys, threading, time, urllib.request, zipfile
from pathlib import Path

APP_NOME = "Orion Video Converter"
VERSAO = "28/12/2026 10:30"
BASE = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
MOTORES = BASE / "motores-orion-video"
CONFIG = BASE / "orion-video-config.json"
ESTADO = BASE / "orion-video-estado.json"
EXT_VIDEO = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".mpg", ".mpeg", ".wmv", ".ts"}
EMBLEMA_B64 = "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"

# Motores oficiais (download na 1ª execução, SHA-256 conferido)
MOTORES_DL = [
    ("Real-ESRGAN ncnn/Vulkan (upscale IA)",
     "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-windows.zip",
     "abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d", "realesrgan"),
    ("RIFE ncnn/Vulkan (aumento de FPS)",
     "https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-windows.zip",
     "d8e4d772d26cd8006ef0ad0bc82eb191b53c68677d1ae2f42506d74cbbbea606", "rife"),
]
FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"  # build oficial gyan.dev; hash via .sha256 do próprio site

PRESETS_COR = {
    "Nenhum": "",
    "Cinema": "eq=contrast=1.08:saturation=1.05:gamma=0.98,vignette=PI/6",
    "Vivo": "eq=contrast=1.10:saturation=1.35:brightness=0.01,vibrance=0.25",
    "Preto profundo (HDR simulado)": "curves=all='0/0 0.12/0.03 0.5/0.52 0.88/0.94 1/1',eq=contrast=1.14:saturation=1.22,vibrance=0.18",
    "HDR vivo": "curves=all='0/0 0.10/0.02 0.5/0.54 0.90/0.97 1/1',eq=contrast=1.16:saturation=1.40:brightness=0.01,vibrance=0.30",
    "Noite limpa": "hqdn3d=6:4:8:6,eq=contrast=1.12:saturation=1.15:gamma=1.05",
}
RESOLUCOES = {"Original (só melhorar)": None, "Full HD 1920": 1920, "2K 2560": 2560,
              "4K 3840": 3840, "2x": "2x", "4x": "4x"}

# ---------- utilidades ----------
def sha256_arquivo(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""): h.update(bloco)
    return h.hexdigest()

def achar_exe(nome):
    for cand in [MOTORES / nome, *MOTORES.rglob(nome)]:
        if cand.is_file(): return cand
    achado = shutil.which(nome.replace(".exe", ""))
    return Path(achado) if achado else None

def ffmpeg(): return achar_exe("ffmpeg.exe") or achar_exe("ffmpeg")
def ffprobe(): return achar_exe("ffprobe.exe") or achar_exe("ffprobe")
def realesrgan(): return achar_exe("realesrgan-ncnn-vulkan.exe") or achar_exe("realesrgan-ncnn-vulkan")
def rife(): return achar_exe("rife-ncnn-vulkan.exe") or achar_exe("rife-ncnn-vulkan")

def baixar(url, destino, log=print, progresso=None):
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino.with_suffix(destino.suffix + ".tmp")
    req = urllib.request.Request(url, headers={"User-Agent": "OrionVideoConverter"})
    with urllib.request.urlopen(req) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0); feito = 0
        while True:
            bloco = r.read(1 << 20)
            if not bloco: break
            f.write(bloco); feito += len(bloco)
            if progresso and total: progresso(feito / total)
    tmp.replace(destino)

def instalar_motores(log=print, progresso=None, com_rife=True):
    MOTORES.mkdir(parents=True, exist_ok=True)
    itens = list(MOTORES_DL) if com_rife else MOTORES_DL[:1]
    total = len(itens) + 1
    for i, (nome, url, sha, pasta) in enumerate(itens, 1):
        exe = realesrgan() if pasta == "realesrgan" else rife()
        if exe: log(f"✓ {nome}: já instalado"); continue
        log(f"Baixando motor {i} de {total}: {nome}...")
        zp = MOTORES / f"{pasta}.zip"
        baixar(url, zp, log, lambda p, i=i: progresso and progresso((i - 1 + p) / total))
        real = sha256_arquivo(zp)
        if real != sha:
            zp.unlink(missing_ok=True)
            raise RuntimeError(f"SHA-256 não confere em {nome}. Download descartado por segurança.")
        with zipfile.ZipFile(zp) as z: z.extractall(MOTORES / pasta)
        zp.unlink(missing_ok=True); log(f"✓ {nome} instalado (SHA-256 conferido)")
    if ffmpeg() and ffprobe():
        log("✓ FFmpeg: já instalado")
    else:
        log(f"Baixando motor {total} de {total}: FFmpeg (gyan.dev)...")
        zp = MOTORES / "ffmpeg.zip"
        baixar(FFMPEG_URL, zp, log, lambda p: progresso and progresso((total - 1 + p) / total))
        try:  # hash oficial publicado ao lado do zip
            esperado = urllib.request.urlopen(FFMPEG_URL + ".sha256", timeout=20).read().decode().split()[0].lower()
            if sha256_arquivo(zp) != esperado:
                zp.unlink(missing_ok=True); raise RuntimeError("SHA-256 do FFmpeg não confere. Download descartado.")
            log("✓ FFmpeg instalado (SHA-256 oficial conferido)")
        except RuntimeError: raise
        except Exception: log("✓ FFmpeg instalado (hash oficial indisponível nesta rede)")
        with zipfile.ZipFile(zp) as z: z.extractall(MOTORES / "ffmpeg")
        zp.unlink(missing_ok=True)
    if progresso: progresso(1.0)
    log("✅ TODOS OS MOTORES BAIXADOS E INSTALADOS — pronto para melhorar vídeos!")

def motores_prontos():
    return bool(ffmpeg() and realesrgan())

# ---------- nuvem: pastas sincronizadas locais ----------
def pastas_nuvem():
    """Detecta pastas locais sincronizadas (sem login extra, sem senha)."""
    casa = Path.home(); achadas = []
    candidatos = [
        ("OneDrive", [os.environ.get("OneDrive"), os.environ.get("OneDriveConsumer"),
                      casa / "OneDrive"]),
        ("Google Drive", [casa / "Google Drive", casa / "Meu Drive",
                          Path("G:/Meu Drive"), Path("G:/My Drive")]),
        ("Dropbox", [casa / "Dropbox"]),
        ("MEGA", [casa / "MEGAsync", casa / "MEGA"]),
        ("pCloud", [casa / "pCloudDrive", Path("P:/")]),
        ("Proton Drive", [casa / "Proton Drive", casa / "ProtonDrive"]),
        ("Box", [casa / "Box"]), ("iCloud Drive", [casa / "iCloudDrive"]),
    ]
    for nome, caminhos in candidatos:
        for c in caminhos:
            if c and Path(c).is_dir():
                achadas.append((nome, Path(c))); break
    # OneDrive corporativo: OneDrive - Empresa
    for p in casa.glob("OneDrive - *"):
        if p.is_dir(): achadas.append((f"OneDrive ({p.name[11:]})", p))
    return achadas

# OAuth oficial (Google Drive API / Microsoft Graph / Dropbox API): estrutura
# preparada — exige Client ID próprio registrado pelo usuário no provedor;
# login sempre no navegador, token local protegido, senha nunca no app.
# Nesta entrega o caminho funcional é a pasta sincronizada (acima).
OAUTH_PROVEDORES = {
    "Google Drive": "https://accounts.google.com/o/oauth2/v2/auth (Drive API v3)",
    "OneDrive": "https://login.microsoftonline.com/common/oauth2/v2.0/authorize (Microsoft Graph)",
    "Dropbox": "https://www.dropbox.com/oauth2/authorize (Dropbox API)",
    "MEGA/pCloud/Proton": "sem OAuth público simples p/ app desktop de terceiros — usar pasta sincronizada",
}

# ---------- vídeo ----------
def sondar(video):
    info = {"largura": 0, "altura": 0, "fps": 30.0, "duracao": 0.0, "audio": False}
    fp = ffprobe()
    if fp:
        try:
            saida = subprocess.run([str(fp), "-v", "quiet", "-print_format", "json",
                                    "-show_streams", "-show_format", str(video)],
                                   capture_output=True, text=True, timeout=60).stdout
            d = json.loads(saida)
            for s in d.get("streams", []):
                if s.get("codec_type") == "video" and not info["largura"]:
                    info["largura"], info["altura"] = s["width"], s["height"]
                    n, _, dd = (s.get("avg_frame_rate") or "30/1").partition("/")
                    info["fps"] = float(n) / max(float(dd or 1), 1) or 30.0
                if s.get("codec_type") == "audio": info["audio"] = True
            info["duracao"] = float(d.get("format", {}).get("duration") or 0)
            return info
        except Exception: pass
    return info

def tamanho_alvo(info, resolucao):
    w, h = info["largura"], info["altura"]
    if not w: return None
    alvo = RESOLUCOES.get(resolucao)
    if alvo is None: return (w, h)
    if alvo == "2x": return (w * 2, h * 2)
    if alvo == "4x": return (w * 4, h * 4)
    escala = alvo / max(w, h)
    return (max(2, round(w * escala / 2) * 2), max(2, round(h * escala / 2) * 2))

def escala_ia(info, alvo):
    if not alvo or not info["largura"]: return 2
    razao = max(alvo) / max(info["largura"], info["altura"])
    return 2 if razao <= 2.2 else (3 if razao <= 3.2 else 4)

def filtros_cor(preset, denoise, nitidez):
    partes = []
    if denoise > 0: partes.append(f"hqdn3d={denoise*1.2:.1f}:{denoise*0.8:.1f}:{denoise*1.8:.1f}:{denoise*1.2:.1f}")
    if PRESETS_COR.get(preset): partes.append(PRESETS_COR[preset])
    if nitidez > 0: partes.append(f"unsharp=5:5:{nitidez:.2f}:5:5:0")
    return ",".join(partes)

class Cancelado(Exception): pass

def rodar(cmd, log, controle=None):
    log("  $ " + " ".join(str(c) for c in cmd[:6]) + " ...")
    flags = subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
    p = subprocess.Popen([str(c) for c in cmd], stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, creationflags=flags)
    if controle is not None: controle["proc"] = p
    for linha in p.stdout:
        if controle and controle.get("cancelar"):
            p.kill(); raise Cancelado()
    p.wait()
    if p.returncode != 0: raise RuntimeError(f"Comando falhou (código {p.returncode}): {cmd[0]}")

def melhorar_video(video, destino, op, log=print, progresso=None, controle=None):
    """Pipeline: extrai quadros -> RIFE (opcional) -> Real-ESRGAN -> FFmpeg (cor+áudio)."""
    video, destino = Path(video), Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    info = sondar(video); alvo = tamanho_alvo(info, op["resolucao"])
    quadros = max(1, int(info["duracao"] * info["fps"])) if info["duracao"] else 0
    log(f"▶ {video.name}: {info['largura']}x{info['altura']} {info['fps']:.0f}fps "
        f"{info['duracao']:.0f}s (~{quadros} quadros) → {alvo[0]}x{alvo[1]}")
    trabalho = destino.parent / f".orion-tmp-{video.stem}"
    if trabalho.exists(): shutil.rmtree(trabalho, ignore_errors=True)
    f_in, f_mid, f_up = trabalho/"in", trabalho/"mid", trabalho/"up"
    for d in (f_in, f_mid, f_up): d.mkdir(parents=True)
    try:
        def etapa(frac, txt):
            log(txt)
            if progresso: progresso(frac)
        etapa(0.02, "  Extraindo quadros...")
        rodar([ffmpeg(), "-y", "-i", video, "-q:v", "2", f_in/"%08d.jpg"], log, controle)
        atual, fps_saida = f_in, info["fps"]
        if op.get("fps2x"):
            if not rife(): raise RuntimeError("Motor RIFE não instalado (instale os motores).")
            etapa(0.15, "  Dobrando FPS com RIFE (IA)...")
            rodar([rife(), "-i", atual, "-o", f_mid, "-m", "rife-v4.6", "-f", "%08d.jpg"], log, controle)
            atual, fps_saida = f_mid, info["fps"] * 2
        if op.get("usar_ia", True):
            esc = escala_ia(info, alvo)
            modelo = "realesrgan-x4plus-anime" if op.get("anime") else "realesrgan-x4plus"
            etapa(0.30, f"  Upscale IA {esc}x ({modelo}) quadro a quadro na GPU...")
            rodar([realesrgan(), "-i", atual, "-o", f_up, "-n", modelo, "-s", str(esc),
                   "-f", "jpg"], log, controle)
            atual = f_up
        etapa(0.80, "  Montando vídeo final (cor, nitidez, áudio original)...")
        vf = f"scale={alvo[0]}:{alvo[1]}:flags=lanczos"
        cor = filtros_cor(op.get("preset", "Preto profundo (HDR simulado)"),
                          op.get("denoise", 2), op.get("nitidez", 0.6))
        if cor: vf += "," + cor
        cmd = [ffmpeg(), "-y", "-framerate", f"{fps_saida:.3f}", "-i", atual/"%08d.jpg",
               "-i", video, "-map", "0:v", "-vf", vf]
        if info["audio"]: cmd += ["-map", "1:a?", "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17",
                "-pix_fmt", "yuv420p", "-shortest", "-movflags", "+faststart", destino]
        rodar(cmd, log, controle)
        etapa(1.0, f"✅ Pronto: {destino.name}")
        return destino
    finally:
        shutil.rmtree(trabalho, ignore_errors=True)

def estimativa(info, op):
    quadros = info["duracao"] * info["fps"] * (2 if op.get("fps2x") else 1)
    # RTX 2060: ~2-5 quadros/s no upscale 1080p; estimativa honesta e conservadora
    seg = quadros / 3.0
    return f"~{seg/60:.0f} min" if seg >= 60 else f"~{seg:.0f} s"

def coletar_videos(caminhos):
    videos = []
    for c in caminhos:
        c = Path(c)
        if c.is_dir():
            videos += sorted(p for p in c.rglob("*") if p.suffix.lower() in EXT_VIDEO)
        elif c.suffix.lower() in EXT_VIDEO: videos.append(c)
    vistos, unicos = set(), []
    for v in videos:
        if str(v) not in vistos: vistos.add(str(v)); unicos.append(v)
    return unicos

def processar_lote(videos, pasta_saida, op, log=print, progresso=None, controle=None):
    pasta_saida = Path(pasta_saida); pasta_saida.mkdir(parents=True, exist_ok=True)
    feitos = []
    for i, v in enumerate(videos, 1):
        if controle and controle.get("cancelar"): log("⏹ Lote cancelado."); break
        while controle and controle.get("pausar") and not controle.get("cancelar"):
            time.sleep(0.4)
        destino = pasta_saida / f"{v.stem} - Orion.mp4"
        if destino.exists() and destino.stat().st_size > 0:
            log(f"⏭ {i}/{len(videos)} já feito, pulando: {destino.name}"); continue
        log(f"— Vídeo {i} de {len(videos)} —")
        try:
            melhorar_video(v, destino, op, log,
                           (lambda f, i=i: progresso and progresso((i-1+f)/len(videos))), controle)
            feitos.append(destino)
        except Cancelado:
            log("⏹ Cancelado pelo usuário."); break
        except Exception as e:
            log(f"⚠ Erro em {v.name}: {e} (lote continua)")
    return feitos

# ---------- interface ----------
TEMAS = {
    "Neon Espacial Orion": dict(bg="#0d0b1e", painel="#171233", texto="#f2efff", mudo="#a79fd6", destaque="#7b2dff", botao="#241a4d"),
    "Preto Premium": dict(bg="#0a0a0a", painel="#161616", texto="#f5f5f5", mudo="#9a9a9a", destaque="#ffb300", botao="#222222"),
    "Claro Elegante": dict(bg="#f4f2fb", painel="#ffffff", texto="#1c1830", mudo="#5c567a", destaque="#5b2ee5", botao="#e6e1fb"),
}

def interface():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    root = tk.Tk(); root.title(f"{APP_NOME} — versão {VERSAO}"); root.geometry("1120x840")
    root.minsize(900, 650)
    try:
        img = tk.PhotoImage(data=EMBLEMA_B64); root.iconphoto(True, img)
    except Exception: img = None
    fila, controle = [], {"pausar": False, "cancelar": False, "proc": None}
    tema = tk.StringVar(value="Neon Espacial Orion")
    widgets_tema = []
    def T(): return TEMAS[tema.get()]
    def aplicar_tema(*_):
        t = T(); root.configure(bg=t["bg"])
        for w, papel in widgets_tema:
            try:
                if papel == "bg": w.configure(bg=t["bg"])
                elif papel == "painel": w.configure(bg=t["painel"])
                elif papel == "texto": w.configure(bg=t["painel"], fg=t["texto"])
                elif papel == "mudo": w.configure(bg=t["painel"], fg=t["mudo"])
                elif papel == "botao": w.configure(bg=t["botao"], fg=t["texto"], activebackground=t["destaque"])
                elif papel == "destaque": w.configure(bg=t["destaque"], fg="#ffffff")
                elif papel == "log": w.configure(bg=t["painel"], fg=t["texto"], insertbackground=t["texto"])
            except Exception: pass
    def reg(w, papel): widgets_tema.append((w, papel)); return w
    def rotulo(pai, txt, papel="texto", fonte=("Segoe UI", 10), **kw):
        return reg(tk.Label(pai, text=txt, font=fonte, **kw), papel)
    def botao(pai, txt, cmd, papel="botao"):
        return reg(tk.Button(pai, text=txt, command=cmd, font=("Segoe UI", 10, "bold"),
                             relief="flat", padx=12, pady=7, cursor="hand2"), papel)

    topo = reg(tk.Frame(root), "painel"); topo.pack(fill="x")
    if img: reg(tk.Label(topo, image=img), "painel").pack(side="left", padx=10, pady=6)
    rotulo(topo, APP_NOME, fonte=("Segoe UI", 17, "bold")).pack(side="left")
    rotulo(topo, f"  versão {VERSAO}  ", "destaque", ("Segoe UI", 9, "bold")).pack(side="left", padx=8)
    rotulo(topo, "Tema:", "mudo").pack(side="right")
    ttk.Combobox(topo, textvariable=tema, values=list(TEMAS), state="readonly", width=20).pack(side="right", padx=8)
    tema.trace_add("write", aplicar_tema)

    corpo = reg(tk.Frame(root), "bg"); corpo.pack(fill="both", expand=True, padx=12, pady=10)
    esq = reg(tk.Frame(corpo), "painel"); esq.pack(side="left", fill="both", expand=True)
    dir_ = reg(tk.Frame(corpo, width=330), "painel"); dir_.pack(side="right", fill="y", padx=(10, 0))

    rotulo(esq, "Vídeos na fila (lote sem limite)", fonte=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=8)
    lista = reg(tk.Listbox(esq, font=("Segoe UI", 10), relief="flat"), "log")
    lista.pack(fill="both", expand=True, padx=10)
    botoes = reg(tk.Frame(esq), "painel"); botoes.pack(fill="x", padx=10, pady=8)
    def atualizar_lista():
        lista.delete(0, "end")
        for v in fila: lista.insert("end", f"🎬 {v.name}  —  {v.parent}")
        status.set(f"{len(fila)} vídeo(s) na fila")
    def adicionar(caminhos):
        novos = [v for v in coletar_videos(caminhos) if v not in fila]
        fila.extend(novos); atualizar_lista()
        log(f"Importado: {len(novos)} vídeo(s). Total na fila: {len(fila)}.")
    botao(botoes, "📁 IMPORTAR PASTA TODA", lambda: (p := filedialog.askdirectory(title="Pasta com vídeos")) and adicionar([p]), "destaque").pack(side="left")
    botao(botoes, "Adicionar vídeos...", lambda: adicionar(filedialog.askopenfilenames(
        title="Vídeos", filetypes=[("Vídeos", "*.mp4 *.mkv *.mov *.avi *.webm *.m4v *.wmv *.ts")]))).pack(side="left", padx=6)
    botao(botoes, "Limpar fila", lambda: (fila.clear(), atualizar_lista())).pack(side="left")

    rotulo(esq, "Nuvem (pastas sincronizadas detectadas — sem login extra):", "mudo").pack(anchor="w", padx=10)
    nuvem_frame = reg(tk.Frame(esq), "painel"); nuvem_frame.pack(fill="x", padx=10, pady=(2, 8))
    def refrescar_nuvem():
        for w in nuvem_frame.winfo_children(): w.destroy()
        achadas = pastas_nuvem()
        if not achadas:
            rotulo(nuvem_frame, "Nenhuma pasta de nuvem detectada (instale OneDrive/Google Drive/Dropbox/MEGA/pCloud/Proton).", "mudo", ("Segoe UI", 9)).pack(anchor="w")
        for nome, caminho in achadas:
            botao(nuvem_frame, f"☁ {nome}", lambda c=caminho: adicionar([c])).pack(side="left", padx=3, pady=2)
    refrescar_nuvem()

    rotulo(dir_, "Melhoria", fonte=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=8)
    resolucao = tk.StringVar(value="4K 3840"); preset = tk.StringVar(value="Preto profundo (HDR simulado)")
    anime = tk.BooleanVar(value=False); fps2x = tk.BooleanVar(value=False); usar_ia = tk.BooleanVar(value=True)
    denoise = tk.DoubleVar(value=2); nitidez = tk.DoubleVar(value=0.6)
    saida = tk.StringVar(value=str(Path.home() / "Videos" / "Orion Video Converter"))
    def campo(txt, var, valores):
        rotulo(dir_, txt, "mudo").pack(anchor="w", padx=10)
        ttk.Combobox(dir_, textvariable=var, values=valores, state="readonly").pack(fill="x", padx=10, pady=(0, 8))
    campo("Resolução alvo:", resolucao, list(RESOLUCOES))
    campo("Preset de cor / HDR simulado:", preset, list(PRESETS_COR))
    for txt, var in [("Upscale com IA (Real-ESRGAN)", usar_ia), ("Vídeo anime/desenho", anime),
                     ("Dobrar FPS com IA (RIFE)", fps2x)]:
        reg(tk.Checkbutton(dir_, text=txt, variable=var, font=("Segoe UI", 10),
                           selectcolor="#7b2dff"), "texto").pack(anchor="w", padx=10)
    for txt, var, mx in [("Redução de ruído", denoise, 6), ("Nitidez", nitidez, 1.5)]:
        rotulo(dir_, txt, "mudo").pack(anchor="w", padx=10)
        reg(tk.Scale(dir_, variable=var, from_=0, to=mx, resolution=0.1, orient="horizontal",
                     relief="flat"), "texto").pack(fill="x", padx=10)
    rotulo(dir_, "Pasta de saída (pode ser pasta da nuvem):", "mudo").pack(anchor="w", padx=10, pady=(8, 0))
    reg(tk.Entry(dir_, textvariable=saida, font=("Segoe UI", 9)), "log").pack(fill="x", padx=10)
    botao(dir_, "Escolher saída...", lambda: (p := filedialog.askdirectory()) and saida.set(p)).pack(anchor="w", padx=10, pady=6)
    for nome, caminho in pastas_nuvem():
        botao(dir_, f"☁ Saída: {nome}", lambda c=caminho: saida.set(str(c / "Orion Video Converter"))).pack(anchor="w", padx=10, pady=2)

    barra = ttk.Progressbar(root, maximum=1.0); barra.pack(fill="x", padx=12)
    status = tk.StringVar(value="Pronto.")
    rotulo(root, "", "mudo").pack()  # respiro
    tk.Label(root, textvariable=status, font=("Segoe UI", 9)).pack(anchor="w", padx=12)
    logbox = reg(tk.Text(root, height=9, font=("Consolas", 9), relief="flat"), "log")
    logbox.pack(fill="x", padx=12, pady=(4, 10))
    def log(msg):
        root.after(0, lambda: (logbox.insert("end", str(msg) + "\n"), logbox.see("end")))
    def opcoes():
        return dict(resolucao=resolucao.get(), preset=preset.get(), anime=anime.get(),
                    fps2x=fps2x.get(), usar_ia=usar_ia.get(), denoise=denoise.get(),
                    nitidez=nitidez.get())
    def em_thread(fn):
        threading.Thread(target=fn, daemon=True).start()
    def instalar():
        try: instalar_motores(log, lambda p: root.after(0, lambda: barra.configure(value=p)))
        except Exception as e: log(f"⚠ Falha ao instalar motores: {e}")
    def converter():
        if not fila: messagebox.showinfo(APP_NOME, "Importe vídeos primeiro."); return
        if not motores_prontos():
            if messagebox.askyesno(APP_NOME, "Motores ainda não instalados. Baixar agora (fontes oficiais)?"):
                em_thread(lambda: (instalar(), converter())); return
            return
        controle.update(pausar=False, cancelar=False)
        for v in fila[:1]:
            log(f"Estimativa honesta p/ 1º vídeo na RTX 2060: {estimativa(sondar(v), opcoes())} "
                "(upscale IA é quadro a quadro; vídeo longo leva tempo).")
        em_thread(lambda: processar_lote(list(fila), saida.get(), opcoes(), log,
                  lambda p: root.after(0, lambda: barra.configure(value=p)), controle))
    acoes = reg(tk.Frame(root), "bg"); acoes.pack(fill="x", padx=12, pady=(0, 12))
    botao(acoes, "⬇ Instalar motores", lambda: em_thread(instalar)).pack(side="left")
    botao(acoes, "▶ MELHORAR VÍDEOS", converter, "destaque").pack(side="left", padx=8)
    botao(acoes, "⏸ Pausar/Continuar", lambda: controle.update(pausar=not controle["pausar"])).pack(side="left")
    botao(acoes, "⏹ Cancelar", lambda: controle.update(cancelar=True)).pack(side="left", padx=8)
    aplicar_tema()
    log(f"{APP_NOME} versão {VERSAO}. Motores: {'instalados ✓' if motores_prontos() else 'clique em Instalar motores'}.")
    log("Nuvem detectada: " + (", ".join(n for n, _ in pastas_nuvem()) or "nenhuma pasta sincronizada"))
    root.mainloop()

def main():
    ap = argparse.ArgumentParser(description=f"{APP_NOME} v{VERSAO} — melhora de vídeo com IA local (Windows).")
    ap.add_argument("--entrada", nargs="*", help="vídeos ou pastas")
    ap.add_argument("--saida", default=str(Path.home() / "Videos" / "Orion Video Converter"))
    ap.add_argument("--resolucao", default="4K 3840", choices=list(RESOLUCOES))
    ap.add_argument("--preset", default="Preto profundo (HDR simulado)", choices=list(PRESETS_COR))
    ap.add_argument("--anime", action="store_true"); ap.add_argument("--fps2x", action="store_true")
    ap.add_argument("--sem-ia", action="store_true")
    ap.add_argument("--denoise", type=float, default=2); ap.add_argument("--nitidez", type=float, default=0.6)
    ap.add_argument("--instalar-motores", action="store_true")
    ap.add_argument("--nuvem", action="store_true", help="lista pastas de nuvem detectadas")
    args = ap.parse_args()
    if args.nuvem:
        for nome, caminho in pastas_nuvem(): print(f"{nome}: {caminho}")
        return
    if args.instalar_motores: instalar_motores(); return
    if args.entrada:
        if not motores_prontos(): instalar_motores()
        op = dict(resolucao=args.resolucao, preset=args.preset, anime=args.anime,
                  fps2x=args.fps2x, usar_ia=not args.sem_ia, denoise=args.denoise,
                  nitidez=args.nitidez)
        processar_lote(coletar_videos(args.entrada), args.saida, op)
        return
    if platform.system() == "Windows":  # esconde console ao abrir com 2 cliques
        try:
            import ctypes
            if ctypes.windll.kernel32.GetConsoleProcessList((ctypes.c_ulong * 2)(), 2) == 1:
                ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)
        except Exception: pass
    interface()

if __name__ == "__main__":
    main()
