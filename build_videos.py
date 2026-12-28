"""Converte os vídeos do portfólio para tocar dentro do artifact (o claude.ai bloqueia o player do YouTube).

Cada vídeo vira v/<nome>.mp4 (H.264 + AAC, faststart, até ~14 MB, abaixo do limite de 15 MB por arquivo)
e v/<nome>.jpg (capa). Pula o que já existe; apague o arquivo para refazer.
Uso: python build_videos.py
"""
import subprocess
import json
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "v"
D = Path(r"D:\Cobli 2025")
ORCS = Path.home() / "Desktop" / "Two Clueless Orcs"
CAP_MB = 13.8

VIDEOS = {  # nome: (arquivo, segundo da capa)
    "abertura-evento": (D / "Anúncios SAL/2026.10_ads evento custo por km/abertura_evento/Renders/abertura_evento_final_16x9.mp4", 6),
    "alerta-camera": (D / "Produto/Vídeo de uso - alerta de posicionamento de rosto/Renders/alerta_posicionamento_rosto_v3_16x9.mp4", 4),
    "cobli-ia": (D / "Produto/Mini vídeos de produto/Renders/mini_01_cobli_ia_16x9.mp4", 14),
    "agro": (D / "Webinars/webinar novembro/video linkedin agro/Renders/linkedin_agro_v2_final_16x9.mp4", 5),
    "lp-nutricao": (D / "Webinars/LP nutrição webinars/Renders/lp_set_cameras_final_v2_16x9.mp4", 5),
    "imersao-cliente": (D / "Eventos/Macor Imersão Estatuto 2026/Renders/macor_imersao_animatic_a_final_broll_16x9.mp4", 8),
    "comparativo": (D / "Social/Infleet ou Cobli/Renders/v2/r3/infleet_v2_16x9.mp4", 8),
    "case-linha-amarela": (D / "Cases/Universaliza/Renders/universaliza_case_v3_16x9.mp4", 6),
    "ad-webinar-a": (D / "Anúncios SAL/2026.11_ads webinar nov26/Renders/webinar_nov26_A_final_9x16.mp4", 3),
    "ad-webinar-b": (D / "Anúncios SAL/2026.11_ads webinar nov26/Renders/webinar_nov26_B_final_9x16.mp4", 3),
    "chuva": (D / "Social/Chuva 5 checagens/Renders/Chuva 5 checagens - reels final 9x16.mp4", 3),
    "custos-escondidos": (D / "Social/03 custos escondidos/Renders/custos_escondidos_final_9x16.mp4", 3),
    "orcs-dark-portal": (ORCS / "01 - The Dark Portal.mp4", 0.8),
    "orcs-corrupted-blood": (ORCS / "02 - Corrupted Blood.mp4", 6),
    "orcs-mankriks-wife": (ORCS / "03 - Mankrik's Wife.mp4", 12),
    "orcs-frostmourne": (ORCS / "04 - Frostmourne.mp4", 0.8),
}


def probe(src):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
                                   "-of", "json", str(src)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in j["streams"])
    return float(j["format"]["duration"]), v["width"], v["height"], has_audio


OUT.mkdir(exist_ok=True)
for name, (src, t_cap) in VIDEOS.items():
    mp4, jpg = OUT / f"{name}.mp4", OUT / f"{name}.jpg"
    dur, w, h, audio = probe(src)
    vertical = h > w
    vk = int(min(1800, (CAP_MB * 8e6 / dur - 96e3) / 1000 * 0.96))
    short = 540 if vk < 650 else 720
    scale = f"scale={short}:-2" if vertical else f"scale=-2:{short}"
    if not mp4.exists():
        log = OUT / f"_{name}"
        base = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", scale, "-c:v", "libx264", "-preset", "slow",
                "-b:v", f"{vk}k", "-maxrate", f"{int(vk * 1.6)}k", "-bufsize", f"{vk * 2}k", "-pix_fmt", "yuv420p", "-r", "30",
                "-passlogfile", str(log)]
        subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", "NUL"], check=True)
        subprocess.run(base + ["-pass", "2"] + (["-c:a", "aac", "-b:a", "96k", "-ac", "2"] if audio else ["-an"]) +
                       ["-movflags", "+faststart", str(mp4)], check=True)
        for f in OUT.glob(f"_{name}*"):
            f.unlink()
    if not jpg.exists():
        pw = 1280 if name == "abertura-evento" else 720
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(min(t_cap, dur / 2)), "-i", str(src), "-frames:v", "1",
                        "-vf", f"scale={pw}:-2" if not vertical else "scale=540:-2", "-q:v", "4", str(jpg)], check=True)
    print(f"{name:20s} {dur:6.1f}s  {short}p  {vk:5d}k  {mp4.stat().st_size / 1e6:5.1f} MB  capa {jpg.stat().st_size / 1e3:4.0f} KB", flush=True)
