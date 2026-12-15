"""
Novaboard - Otomatik Uygulama İçi Güncelleme (In-App Auto-Updater) Modülü.

Çalışma Mantığı:
  1. Uygulama açıldıktan kısa bir süre sonra (root.after + daemon thread) arka planda
     GitHub Releases API'sine (https://api.github.com/repos/EfeSacli/novaboard/releases/latest)
     sessizce istek atar.
  2. Gelen 'tag_name' (örn: 'v1.3.1') ile yerel CURRENT_VERSION sürümünü karşılaştırır.
  3. GitHub'daki sürüm daha yüksekse ana Tkinter thread'inde kullanıcıya
     "Yeni sürüm var" onay penceresi gösterir.
  4. Kullanıcı "Evet" derse görünür bir indirme ilerleme penceresi açılır, dosya TEMP
     klasörüne .part olarak indirilip doğrulanır (PE/MZ veya DEB kontrolü).
  5. İndirme tamamlandığında Windows'ta harici bir UTF-8 güncelleme betiği başlatılıp
     mevcut süreç kapatılır; yeni sürüm yerine kopyalanıp çalıştırılır ve eski kurulumsuz
     .exe dosyası kilit açılana kadar denenip kesin olarak silinir.
"""
import ctypes
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import urllib.request
import webbrowser
import tkinter as tk
from tkinter import messagebox

try:
    import customtkinter as ctk
except Exception:
    ctk = None

try:
    from ui_kit import run_modal, font as ui_font, button as ui_button, RADIUS_CARD
    from theme_manager import THEMES, DEFAULT_THEME_ID
except Exception:  # ui_kit olmadan da çalışabilsin
    ui_font = ui_button = None
    RADIUS_CARD = 14
    THEMES, DEFAULT_THEME_ID = {}, None

    def run_modal(fn, *args, **kwargs):
        return fn(*args, **kwargs)


def _dialog_theme(parent):
    """Ana pencerenin o anki teması; bulunamazsa Defter."""
    tm = getattr(parent, "tm", None)
    try:
        return tm.get_theme()
    except Exception:
        return THEMES.get(DEFAULT_THEME_ID)

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

CURRENT_VERSION = "1.4.0"
GITHUB_REPO = "EfeSacli/novaboard"
GITHUB_API_LATEST = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
RAW_SURUMLER_BASE = f"https://github.com/{GITHUB_REPO}/raw/main/surumler"


def parse_version_tuple(version_str: str) -> tuple:
    """'v1.1.0', '1.0.0-beta' gibi sürüm etiketlerini (1, 1, 0) sayısal demetine çevirir."""
    cleaned = (version_str or "").strip().lstrip("vV")
    nums = [int(n) for n in re.findall(r"\d+", cleaned)]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


def is_newer_version(remote_tag: str, local_version: str = CURRENT_VERSION) -> bool:
    """GitHub'daki sürüm yerel sürümden daha yüksekse True döndürür."""
    try:
        return parse_version_tuple(remote_tag) > parse_version_tuple(local_version)
    except Exception:
        return False


def _http_get_json(url: str, timeout: int = 6) -> dict:
    """requests varsa requests ile, yoksa urllib ile JSON verisini çeker."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"Novaboard-Updater/{CURRENT_VERSION}",
    }
    if HAS_REQUESTS:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.json()

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _select_best_asset(release_data: dict) -> tuple:
    """
    Release JSON verisinden işletim sistemine en uygun indirme bağlantısını ve dosya adını seçer.
    Eğer Release'e doğrudan binary asset yüklenmemişse repo içindeki surumler/ klasörüne yedek bağlantı kurar.
    Dönüş: (download_url, filename, sha256_hex_or_empty)
    """
    assets = release_data.get("assets") or []
    remote_tag = (release_data.get("tag_name") or "v1.3.0").strip()
    ver_num = remote_tag.lstrip("vV") or "1.3.0"
    v_folder = f"v{ver_num}"
    is_win = sys.platform == "win32"

    if is_win:
        # Windows 11 Akıllı Uygulama Denetimi (Smart App Control) Inno Setup'ın TEMP klasöründe
        # oluşturduğu .tmp kurulum sihirbazını (Hata 4551) engelleyebildiği için, hem Kurulumlu
        # hem Kurulumsuz güncellemelerde doğrudan saf çalıştırılabilir ikiliyi (Kurulumsuz .exe)
        # indirip mevcut çalışan .exe'nin yerine yazarız.
        exe_assets = [a for a in assets if a.get("name", "").lower().endswith(".exe")]
        zip_assets = [
            a for a in assets
            if a.get("name", "").lower().endswith(".zip") and "windows" in a.get("name", "").lower()
        ]

        if exe_assets:
            preferred = [
                a for a in exe_assets
                if "kurulumsuz" in a.get("name", "").lower() or "portable" in a.get("name", "").lower()
            ]
            chosen = preferred[0] if preferred else exe_assets[0]
            return chosen.get("browser_download_url"), chosen.get("name"), _asset_sha256(chosen)

        if zip_assets:
            z = zip_assets[0]
            return z.get("browser_download_url"), z.get("name"), _asset_sha256(z)

        fallback_name = f"Novaboard-Windows-Kurulumsuz-v{ver_num}.exe"
        return f"{RAW_SURUMLER_BASE}/{v_folder}/{fallback_name}", fallback_name, ""

    # Pardus / Linux
    deb_assets = [a for a in assets if a.get("name", "").lower().endswith(".deb")]
    if deb_assets:
        d = deb_assets[0]
        return d.get("browser_download_url"), d.get("name"), _asset_sha256(d)
    fallback_name = f"Novaboard-Pardus-Kurulumlu-v{ver_num}.deb"
    return f"{RAW_SURUMLER_BASE}/{v_folder}/{fallback_name}", fallback_name, ""


def _asset_sha256(asset: dict) -> str:
    """GitHub Releases API'nin verdiği 'digest' alanından (\"sha256:<hex>\") SHA-256 değerini okur."""
    digest = (asset or {}).get("digest") or ""
    if isinstance(digest, str) and digest.lower().startswith("sha256:"):
        return digest.split(":", 1)[1].strip().lower()
    return ""


def _sha256_of_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_linux_package_install() -> bool:
    """Pardus'ta uygulama .deb ile (/opt veya /usr altına) mı kurulmuş, yoksa kurulumsuz klasörden mi çalışıyor?"""
    app_dir = os.path.dirname(os.path.abspath(__file__))
    return app_dir.startswith(("/opt/", "/usr/"))


def _validate_downloaded_binary(file_path: str, filename: str):
    """İndirilen güncelleme dosyasının bozuk veya HTML hata sayfası olmadığını doğrular."""
    if not os.path.exists(file_path):
        raise RuntimeError("İndirilen güncelleme dosyası bulunamadı.")

    size = os.path.getsize(file_path)
    low = filename.lower()
    if low.endswith(".exe"):
        if size < 500_000:
            raise RuntimeError("İndirilen kurulum dosyası eksik veya bozuk görünüyor.")
        with open(file_path, "rb") as f:
            if f.read(2) != b"MZ":
                raise RuntimeError("İndirilen dosya geçerli bir Windows çalıştırılabilir dosyası değil.")
    elif low.endswith(".deb"):
        if size < 10_000:
            raise RuntimeError("İndirilen Pardus paketi eksik veya bozuk görünüyor.")
        with open(file_path, "rb") as f:
            if f.read(7) != b"!<arch>":
                raise RuntimeError("İndirilen dosya geçerli bir Debian (.deb) paketi değil.")
    elif size < 1024:
        raise RuntimeError("İndirilen güncelleme dosyası doğrulanamadı.")


def _download_file(url: str, dest_path: str, on_progress=None, timeout: int = 60, cancel_check=None,
                   expected_sha256: str = ""):
    """Dosyayı geçici .part dosyasına indirir, doğrular ve hedef yola taşır."""
    headers = {"User-Agent": f"Novaboard-Updater/{CURRENT_VERSION}"}
    part_path = dest_path + ".part"
    for p in (part_path, dest_path):
        if os.path.exists(p):
            try:
                os.remove(p)
            except Exception:
                pass

    last_reported_pct = -1

    def _emit(dl, tot):
        nonlocal last_reported_pct
        if not on_progress:
            return
        pct = min(100, int(dl * 100 / tot)) if tot > 0 else 0
        if pct != last_reported_pct or dl == tot:
            last_reported_pct = pct
            on_progress(dl, tot)

    try:
        if HAS_REQUESTS:
            with requests.get(url, headers=headers, stream=True, timeout=(15, timeout)) as r:
                r.raise_for_status()
                total = int(r.headers.get("Content-Length") or 0)
                downloaded = 0
                with open(part_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if cancel_check and cancel_check():
                            raise InterruptedError("İndirme kullanıcı tarafından iptal edildi.")
                        if not chunk:
                            continue
                        f.write(chunk)
                        downloaded += len(chunk)
                        _emit(downloaded, total)
        else:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                total = int(resp.headers.get("Content-Length") or 0)
                downloaded = 0
                with open(part_path, "wb") as f:
                    while True:
                        if cancel_check and cancel_check():
                            raise InterruptedError("İndirme kullanıcı tarafından iptal edildi.")
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        _emit(downloaded, total)

        _validate_downloaded_binary(part_path, os.path.basename(dest_path))
        if expected_sha256 and _sha256_of_file(part_path) != expected_sha256:
            raise RuntimeError("İndirilen dosyanın doğrulama özeti (SHA-256) eşleşmiyor; dosya bozuk veya değiştirilmiş.")
        os.replace(part_path, dest_path)
    except Exception:
        if os.path.exists(part_path):
            try:
                os.remove(part_path)
            except Exception:
                pass
        raise


def _get_clean_env() -> dict:
    """
    PyInstaller 6.x --onefile çalışırken ortam değişkenlerine (_PYI_APPLICATION_HOME_DIR,
    _PYI_PARENT_PROCESS_LEVEL, _PYI_ARCHIVE_FILE, _MEIPASS2 vb.) kendi geçici _MEI klasörünü yazar.
    Yeni .exe başlatılırken bu değişkenler temizlenmezse yeni süreç eski silinen _MEI
    klasöründe python DLL'i arar ve hata verir.
    """
    if sys.platform == "win32":
        try:
            ctypes.windll.kernel32.SetDllDirectoryW(None)
        except Exception:
            pass

    clean_env = os.environ.copy()
    clean_env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    for key in list(clean_env.keys()):
        if key.startswith(("_PYI", "PYI", "_MEI")) and key != "PYINSTALLER_RESET_ENVIRONMENT":
            clean_env.pop(key, None)
    for key in ("PYTHONPATH", "PYTHONHOME", "TCL_LIBRARY", "TK_LIBRARY"):
        clean_env.pop(key, None)

    old_mei = getattr(sys, "_MEIPASS", None)
    path_val = clean_env.get("PATH", "")
    if path_val:
        parts = path_val.split(os.pathsep)
        filtered = [
            p for p in parts
            if "_MEI" not in p and (not old_mei or os.path.normcase(old_mei) not in os.path.normcase(p))
        ]
        clean_env["PATH"] = os.pathsep.join(filtered)
    return clean_env


def _is_dir_writable(dir_path: str) -> bool:
    try:
        probe = os.path.join(dir_path, f".nb_write_test_{os.getpid()}.tmp")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(probe)
        return True
    except Exception:
        return False


def _build_windows_update_bat(
    bat_path: str,
    downloaded_path: str,
    target_exe: str,
    old_exe_to_delete: str,
    cur_dir: str,
):
    """
    Eski Novaboard süreci ve PyInstaller bootloader kilidi kapandıktan sonra:
      1) Yeni .exe'yi hedef yola kopyalar (gerekirse çalışan hedefi .old olarak kenara alır),
      2) Yeni .exe'yi temiz ortamla başlatır,
      3) Eski kurulumsuz .exe ve .old artıklarını bootloader kilidi açılana kadar deneyip siler,
      4) Kendini ve TEMP kopyasını temizler.
    """
    lines = [
        "@echo off",
        "chcp 65001 >nul",
        'set "PYINSTALLER_RESET_ENVIRONMENT=1"',
        'set "_PYI_APPLICATION_HOME_DIR="',
        'set "_PYI_PARENT_PROCESS_LEVEL="',
        'set "_PYI_ARCHIVE_FILE="',
        'set "_MEIPASS2="',
        'set "_MEIPASS="',
        'set "PYTHONPATH="',
        'set "PYTHONHOME="',
        'set "TCL_LIBRARY="',
        'set "TK_LIBRARY="',
        f'set "SRC={downloaded_path}"',
        f'set "DST={target_exe}"',
        f'set "OLD={old_exe_to_delete}"',
        f'set "CURDIR={cur_dir}"',
        "set COPY_TRIES=0",
        "set DEL_TRIES=0",
        "ping 127.0.0.1 -n 2 >nul",
        "",
        ":copy_loop",
        "set /a COPY_TRIES+=1",
        'if exist "%DST%" move /y "%DST%" "%DST%.old" >nul 2>&1',
        'copy /y "%SRC%" "%DST%" >nul 2>&1',
        "if not errorlevel 1 (",
        '    if exist "%DST%" goto :copied',
        ")",
        "if %COPY_TRIES% GEQ 30 (",
        '    start "" "%SRC%"',
        "    goto :cleanup_self",
        ")",
        "ping 127.0.0.1 -n 2 >nul",
        "goto :copy_loop",
        "",
        ":copied",
        'start "" /D "%CURDIR%" "%DST%"',
        "",
        ":del_loop",
        "set /a DEL_TRIES+=1",
        'if exist "%DST%.old" del /f /q "%DST%.old" >nul 2>&1',
        'if not "%OLD%"=="" (',
        '    if exist "%OLD%" del /f /q "%OLD%" >nul 2>&1',
        ")",
        'if not exist "%DST%.old" (',
        '    if "%OLD%"=="" goto :cleanup_src',
        '    if not exist "%OLD%" goto :cleanup_src',
        ")",
        "if %DEL_TRIES% GEQ 30 goto :cleanup_src",
        "ping 127.0.0.1 -n 2 >nul",
        "goto :del_loop",
        "",
        ":cleanup_src",
        'del /f /q "%SRC%" >nul 2>&1',
        "",
        ":cleanup_self",
        '(goto) 2>nul & del /f /q "%~f0"',
    ]
    with open(bat_path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("\r\n".join(lines) + "\r\n")


def _launch_downloaded_update_and_exit(downloaded_path: str, root_window=None) -> bool:
    """
    İndirilen yeni sürümü güvenli şekilde uygular, eski sürümü temizler ve uygulamadan çıkar.
    Güncelleme başlatılamazsa (ör. yönetici izni verilmedi) çıkmaz ve False döner.
    """
    clean_env = _get_clean_env()

    if sys.platform == "win32":
        is_frozen = getattr(sys, "frozen", False)
        current_exe = os.path.abspath(sys.executable)
        no_win_flag = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        detach_flags = (
            getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            | no_win_flag
        )

        if is_frozen and downloaded_path.lower().endswith(".exe") and os.path.exists(current_exe):
            cur_dir = os.path.dirname(current_exe)
            dl_name = os.path.basename(downloaded_path)
            cur_base_lower = os.path.basename(current_exe).lower()

            # Kurulumlu sürümde (Novaboard.exe) kısayolların bozulmaması için dosya adını koru;
            # Kurulumsuz tek dosya sürümde yeni sürüm adıyla kaydet ve eski sürümü sil.
            if cur_base_lower == "novaboard.exe":
                target_exe = current_exe
                old_exe_to_delete = ""
            else:
                target_exe = os.path.join(cur_dir, dl_name)
                old_exe_to_delete = (
                    current_exe
                    if os.path.normcase(target_exe) != os.path.normcase(current_exe)
                    else ""
                )

            bat_dir = os.path.dirname(downloaded_path)
            bat_path = os.path.join(bat_dir, "apply_update.bat")
            _build_windows_update_bat(bat_path, downloaded_path, target_exe, old_exe_to_delete, cur_dir)

            launched = False
            if _is_dir_writable(cur_dir):
                subprocess.Popen(
                    ["cmd.exe", "/c", bat_path],
                    env=clean_env,
                    cwd=bat_dir,
                    close_fds=True,
                    creationflags=detach_flags,
                )
                launched = True
            else:
                # Program Files gibi yönetici izni gerektiren klasörlerde UAC ile güncelle
                try:
                    ret = ctypes.windll.shell32.ShellExecuteW(
                        None, "runas", "cmd.exe", f'/c "{bat_path}"', bat_dir, 0
                    )
                    launched = ret > 32
                except Exception:
                    launched = False

            if not launched:
                # Yönetici izni verilmedi: TEMP'teki kopyayı çalıştırıp kurulu sürümü eski bırakmak
                # yerine uygulamayı açık tut ve kullanıcıyı bilgilendir.
                try:
                    os.remove(bat_path)
                except Exception:
                    pass
                return False
        else:
            subprocess.Popen(
                [downloaded_path],
                env=clean_env,
                cwd=os.path.dirname(downloaded_path),
                close_fds=True,
                creationflags=detach_flags,
            )

        if root_window is not None:
            try:
                root_window.destroy()
            except Exception:
                pass
        os._exit(0)
    else:
        for opener in ("xdg-open", "gio"):
            args = [opener, "open", downloaded_path] if opener == "gio" else [opener, downloaded_path]
            try:
                subprocess.Popen(
                    args,
                    env=clean_env,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                break
            except Exception:
                continue
        if root_window is not None:
            try:
                root_window.destroy()
            except Exception:
                pass
        os._exit(0)


class _UpdateProgressDialog:
    """Güncelleme indirilirken kullanıcıya canlı ilerleme yüzdesi ve iptal seçeneği sunar."""

    def __init__(self, parent, remote_tag: str):
        self.parent = parent
        self.cancelled = False
        self._closed = False

        win_cls = ctk.CTkToplevel if ctk is not None else tk.Toplevel
        self.win = win_cls(parent)
        self.win.title("Novaboard güncelleniyor")
        self.win.resizable(False, False)
        try:
            self.win.attributes("-topmost", True)
        except Exception:
            pass
        try:
            self.win.transient(parent)
        except Exception:
            pass
        self.win.protocol("WM_DELETE_WINDOW", self.cancel)

        w, h = 440, 190
        try:
            px = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
            py = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        except Exception:
            px, py = 200, 200
        self.win.geometry(f"{w}x{h}+{max(20, px)}+{max(20, py)}")

        t = _dialog_theme(parent)
        if ctk is not None and ui_font is not None and t:
            try:
                self.win.configure(fg_color=t["bg_main"])
            except Exception:
                pass
            wrap = ctk.CTkFrame(self.win, corner_radius=RADIUS_CARD, fg_color=t["bg_card"], border_width=1,
                                border_color=t["border"])
            wrap.pack(fill="both", expand=True, padx=14, pady=14)

            ctk.CTkLabel(
                wrap, text=f"Novaboard {remote_tag} indiriliyor", font=ui_font(15, bold=True),
                text_color=t["text_primary"],
            ).pack(anchor="w", padx=18, pady=(16, 2))

            self.status_lbl = ctk.CTkLabel(
                wrap, text="Sunucuya bağlanılıyor…", font=ui_font(13), text_color=t["text_secondary"],
            )
            self.status_lbl.pack(anchor="w", padx=18, pady=(0, 10))

            self.progress_bar = ctk.CTkProgressBar(wrap, height=8, corner_radius=4, progress_color=t["accent"],
                                                   fg_color=t["paper_line"])
            self.progress_bar.pack(fill="x", padx=18, pady=(0, 12))
            self.progress_bar.set(0.0)

            btn = ui_button(wrap, "İptal", width=96, height=38, command=self.cancel)
            btn.configure(fg_color=t["bg_card"], hover_color=t["bg_hover"], text_color=t["text_primary"],
                          border_color=t["border"])
            btn.pack(anchor="e", padx=18, pady=(0, 14))
        else:
            self.status_lbl = tk.Label(self.win, text="Sunucuya bağlanılıyor…")
            self.status_lbl.pack(pady=16)
            self.progress_bar = None
            tk.Button(self.win, text="İptal", command=self.cancel).pack(pady=8)

    def set_progress(self, downloaded: int, total: int):
        if self._closed or not self.win.winfo_exists():
            return
        dl_mb = downloaded / (1024 * 1024)
        if total > 0:
            pct = min(100, int(downloaded * 100 / total))
            tot_mb = total / (1024 * 1024)
            txt = f"%{pct}  ·  {dl_mb:.1f} / {tot_mb:.1f} MB"
            if self.progress_bar is not None:
                self.progress_bar.set(min(1.0, downloaded / float(total)))
        else:
            txt = f"{dl_mb:.1f} MB indirildi"
        self.status_lbl.configure(text=txt)

    def set_status(self, text: str):
        if self._closed or not self.win.winfo_exists():
            return
        self.status_lbl.configure(text=text)

    def cancel(self):
        self.cancelled = True
        self.close()

    def close(self):
        if self._closed:
            return
        self._closed = True
        try:
            if self.win.winfo_exists():
                self.win.destroy()
        except Exception:
            pass


class AutoUpdater:
    """
    Tkinter / CustomTkinter ana penceresine bağlanan otomatik güncelleme denetleyicisi.
    """

    SKIP_SETTING_KEY = "update_skipped_version"

    def __init__(self, root_window, data_manager=None):
        self.root = root_window
        self.dm = data_manager
        self._updating = False
        self._prompted = False

    def schedule_check(self, delay_ms: int = 2500):
        """Uygulama açıldıktan delay_ms milisaniye sonra arka planda güncelleme kontrolünü başlatır."""
        try:
            self.root.after(delay_ms, self._start_check_thread)
        except Exception:
            pass

    def _start_check_thread(self):
        threading.Thread(target=self._check_worker, daemon=True).start()

    def _skipped_version(self) -> str:
        try:
            return (self.dm.get_setting(self.SKIP_SETTING_KEY, "") or "") if self.dm else ""
        except Exception:
            return ""

    def _check_worker(self):
        """Arka plan thread'i: GitHub API'sini sorgular, yeni sürüm varsa UI thread'ine bildirir."""
        try:
            release_data = _http_get_json(GITHUB_API_LATEST, timeout=6)
            remote_tag = (release_data.get("tag_name") or "").strip()
            if not remote_tag or not is_newer_version(remote_tag, CURRENT_VERSION):
                return
            if parse_version_tuple(remote_tag) == parse_version_tuple(self._skipped_version() or "0"):
                return  # Öğretmen bu sürümü atlamayı seçti

            download_url, filename, sha256 = _select_best_asset(release_data)
            if not download_url or not filename:
                return

            release_title = (release_data.get("name") or remote_tag).strip()
            release_page = release_data.get("html_url") or f"https://github.com/{GITHUB_REPO}/releases/latest"
            info = {
                "tag": remote_tag,
                "title": release_title,
                "url": download_url,
                "filename": filename,
                "sha256": sha256,
                "page": release_page,
            }
            try:
                self.root.after(0, lambda: self._prompt_user_on_ui(info))
            except Exception:
                pass
        except Exception:
            return

    def _prompt_user_on_ui(self, info: dict):
        """Ana Tkinter thread'inde kullanıcıya güncelleme sorusunu gösterir."""
        if self._updating or self._prompted or not self.root.winfo_exists():
            return
        # Ders sırasında (kalem/çekmece modunda ana pencere gizliyken) sınıfın önünde soru açma;
        # öğretmen ana pencereye dönünce sor.
        try:
            if self.root.state() == "withdrawn":
                self.root.after(30_000, lambda: self._prompt_user_on_ui(info))
                return
        except Exception:
            return
        self._prompted = True

        remote_tag = info["tag"]
        msg = (
            f"Novaboard'un yeni bir sürümü mevcut!\n\n"
            f"• Mevcut Sürüm: v{CURRENT_VERSION}\n"
            f"• Yeni Sürüm: {remote_tag} ({info['title']})\n\n"
            f"Evet: Şimdi indir ve kur\n"
            f"Hayır: Bu sürümü atla (bir daha sorma)\n"
            f"İptal: Daha sonra hatırlat"
        )
        answer = run_modal(messagebox.askyesnocancel, "Yeni sürüm var", msg, parent=self.root)
        if answer is None:
            return
        if answer is False:
            if self.dm is not None:
                try:
                    self.dm.set_setting(self.SKIP_SETTING_KEY, remote_tag)
                except Exception:
                    pass
            return

        # Pardus'ta kurulumsuz klasörden çalışılıyorsa .deb (yönetici şifresi ister) indirmek yerine
        # sürüm sayfasını aç: öğretmen uygun paketi (kurulumsuz .zip) oradan indirir.
        if sys.platform != "win32" and not _is_linux_package_install():
            try:
                webbrowser.open(info["page"])
            except Exception:
                pass
            return

        self._updating = True
        dlg = _UpdateProgressDialog(self.root, remote_tag)
        self._log_to_status_bar(f"Downloading update {remote_tag} ({info['filename']})...")
        threading.Thread(
            target=self._download_and_apply_worker,
            args=(info, dlg),
            daemon=True,
        ).start()

    def _log_to_status_bar(self, text: str):
        try:
            if hasattr(self.root, "log_action"):
                self.root.log_action(text)
        except Exception:
            pass

    def _download_and_apply_worker(self, info: dict, dlg: _UpdateProgressDialog):
        """Arka planda yeni sürümü TEMP klasörüne indirir, doğrular ve güncelleme betiğiyle başlatır."""
        try:
            temp_dir = os.path.join(tempfile.gettempdir(), "Novaboard_Update")
            os.makedirs(temp_dir, exist_ok=True)
            dest_path = os.path.join(temp_dir, info["filename"])

            def _on_prog(dl, tot):
                try:
                    self.root.after(0, lambda d=dl, t=tot: dlg.set_progress(d, t))
                except Exception:
                    pass

            _download_file(
                info["url"],
                dest_path,
                on_progress=_on_prog,
                timeout=60,
                cancel_check=lambda: dlg.cancelled,
                expected_sha256=info.get("sha256", ""),
            )

            if dlg.cancelled:
                self._updating = False
                return

            def _apply_on_ui():
                dlg.set_status("Doğrulandı. Yeni sürüm açılıyor…")
                dlg.close()
                applied = _launch_downloaded_update_and_exit(dest_path, root_window=self.root)
                if applied is False:
                    self._updating = False
                    run_modal(
                        messagebox.showwarning,
                        "Güncelleme uygulanamadı",
                        "Novaboard yönetici izni gerektiren bir klasöre kurulu ve izin verilmedi.\n\n"
                        "Program şu anki sürümle çalışmaya devam ediyor. Güncellemek için okul "
                        "BT sorumlusundan yardım alabilir veya yeni sürümü kurulumsuz (.exe) olarak "
                        f"kullanabilirsiniz:\n{dest_path}",
                        parent=self.root,
                    )

            self.root.after(0, _apply_on_ui)
        except InterruptedError:
            self._updating = False
            try:
                self.root.after(0, dlg.close)
            except Exception:
                pass
        except Exception as err:
            self._updating = False
            err_msg = str(err)

            def _show_err():
                dlg.close()
                self._log_to_status_bar(f"Update download failed: {err_msg}")
                if self.root.winfo_exists():
                    run_modal(
                        messagebox.showerror,
                        "Güncelleme başarısız",
                        f"Güncelleme indirilirken veya uygulanırken bir hata oluştu:\n\n{err_msg}\n\n"
                        f"İnternet bağlantınızı kontrol edip tekrar deneyebilirsiniz.",
                        parent=self.root,
                    )

            try:
                self.root.after(0, _show_err)
            except Exception:
                pass
