import os
import sys
import subprocess

# --- AUTOMATIC PACKAGE INSTALLER (KUCHIYOSE NO JUTSU) ---
def install_dependencies():
    # Format: {"nama_module_di_python": "nama_package_di_pip"}
    required_packages = {
        "yt_dlp": "yt-dlp", 
        "questionary": "questionary", 
        "rich": "rich"
    }
    
    for module_name, pip_name in required_packages.items():
        try:
            __import__(module_name)
        except ImportError:
            print(f"[*] Ara ara~ Sepertinya {pip_name} belum terpasang, Senpai.")
            print(f"[*] Mengeksekusi auto-install untuk {pip_name}...")
            # Menjalankan perintah pip install secara senyap lewat sistem
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
            print(f"[+] {pip_name} berhasil di-summon!\n")

# Jalankan mantra instalasi sebelum memanggil module utama
install_dependencies()

# --- IMPORT UTAMA ---
import yt_dlp
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

def clear_screen():
    os.system('clear' if os.name == 'posix' else 'cls')

def display_header():
    clear_screen()
    # ASCII Art Baru untuk YTDLP
    header_text = """
  ██╗   ██╗████████╗██████╗ ██╗     ██████╗ 
  ╚██╗ ██╔╝╚══██╔══╝██╔══██╗██║     ██╔══██╗
   ╚████╔╝    ██║   ██║  ██║██║     ██████╔╝
    ╚██╔╝     ██║   ██║  ██║██║     ██╔═══╝ 
     ██║      ██║   ██████╔╝███████╗██║     
     ╚═╝      ╚═╝   ╚═════╝ ╚══════╝╚═╝     
       
    """
    console.print(Panel(Text(header_text, style="bold cyan", justify="center"), border_style="bold magenta"))

def main():
    display_header()
    
    # [1] INPUT TARGET
    url = questionary.text("🔗 Masukkan Link Target (Video/Playlist/Anisong):").ask()
    if not url:
        console.print("[bold red]Nani?! Link kosong! Misi dibatalkan.[/bold red]")
        return

    # [2] PILIH TIPE FORMAT
    format_choice = questionary.select(
        "🛠️ Pilih Senjata Utama (Format):",
        choices=[
            questionary.Choice("MKV  (Archive Otaku - Kualitas Dewa)", "mkv"),
            questionary.Choice("MP4  (Universal Normie - Support di HP/TV)", "mp4"),
            questionary.Choice("MP3  (Audio - Waifu ASMR/Anisong 320k)", "mp3"),
            questionary.Choice("OPUS (Next-Gen Audio - File Kecil, Suara Jernih)", "opus"),
            questionary.Choice("FLAC (Studio Ghibli Tier - Lossless Audio)", "flac")
        ],
        style=questionary.Style([('highlighted', 'fg:cyan bold')])
    ).ask()

    # Base yt-dlp Options
    ydl_opts = {
        'outtmpl': 'downloads/%(playlist_title)s/%(title)s.%(ext)s' if 'playlist' in url else 'downloads/%(title)s.%(ext)s',
        'writethumbnail': True,
        'concurrent_fragment_downloads': 10, # MULTI-THREADING SUPER CEPAT
        'postprocessors': [{'key': 'FFmpegMetadata'}, {'key': 'EmbedThumbnail'}]
    }

    # [3] LOGIKA KUALITAS & FITUR OP
    if format_choice in ["mkv", "mp4"]:
        # Sub-Menu Resolusi
        res_choice = questionary.select(
            "📺 Resolusi Mata Sharingan:",
            choices=["4320 (8K)", "2160 (4K)", "1080 (FHD)", "720 (HD)"]
        ).ask().split(" ")[0]

        # Fitur OP: SponsorBlock
        sponsor_block = questionary.confirm("🚀 Aktifkan SponsorBlock? (Otomatis potong sponsor/intro di video)").ask()

        ydl_opts.update({
            'format': f'bestvideo[height<={res_choice}]+bestaudio/best',
            'merge_output_format': format_choice,
        })

        if sponsor_block:
            ydl_opts['postprocessors'].append({
                'key': 'SponsorBlock',
                'categories': ['sponsor', 'intro', 'outro', 'interaction']
            })

    else:
        # Audio Configuration
        quality = '320' if format_choice == 'mp3' else '0'
        ydl_opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [
                {'key': 'FFmpegExtractAudio', 'preferredcodec': format_choice, 'preferredquality': quality},
                {'key': 'EmbedThumbnail'},
                {'key': 'FFmpegMetadata'}
            ]
        })

    # [4] EXECUTION
    display_header()
    console.print(f"[bold green]>>> SYSTEM LINK: MENGHUBUNGKAN KE SERVER...[/bold green]")
    console.print(f"[bold yellow]Target:[/bold yellow] {url}")
    console.print(f"[bold yellow]Format:[/bold yellow] {format_choice.upper()}\n")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        console.print("\n[bold cyan]MISSION ACCOMPLISHED![/bold cyan]")
        console.print("[bold green]File kamu tersimpan aman di folder 'downloads', Senpai![/bold green]")
    except Exception as e:
        console.print(f"\n[bold red]FATAL ERROR (Sepertinya butuh FFmpeg / Koneksi putus): {e}[/bold red]")

if __name__ == "__main__":
    main()
