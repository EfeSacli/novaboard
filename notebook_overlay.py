import os
import sys
import math
import random
import tempfile
import subprocess
from datetime import datetime
import tkinter as tk
import customtkinter as ctk

from ui_kit import current_family, resolve_family


def _capture_linux_desktop_bg(win):
    """
    Pardus / Linux X11 üzerinde Tk -transparentcolor desteklenmediği için
    pencere gösterilmeden önce canlı masaüstü görüntüsünü yakalar.
    Böylece animasyon sırasında siyah/lacivert arka plan çıkmadan gerçek şeffaf görünüm sağlanır.
    Dönüş: (PhotoImage veya None, temizlenecek_geçici_dosya veya None)
    """
    try:
        win.withdraw()
        win.update_idletasks()
    except Exception:
        pass

    tmp_png = None
    # 1) PIL ImageGrab (tercihen ImageTk ile bellekte, yoksa PNG -> tk.PhotoImage)
    try:
        from PIL import ImageGrab
        grabbed = ImageGrab.grab()
        try:
            from PIL import ImageTk
            return ImageTk.PhotoImage(grabbed), None
        except Exception:
            fd, tmp_png = tempfile.mkstemp(prefix="novaboard_bg_", suffix=".png")
            os.close(fd)
            grabbed.save(tmp_png, "PNG")
            return tk.PhotoImage(file=tmp_png), tmp_png
    except Exception:
        if tmp_png and os.path.exists(tmp_png):
            try:
                os.remove(tmp_png)
            except Exception:
                pass
        tmp_png = None

    # 2) Yedek: Pardus XFCE / X11 ekran görüntüsü araçları -> tk.PhotoImage (ImageTk gerektirmez)
    for cmd_tpl in (
        ["xfce4-screenshooter", "-f", "-s", "{out}"],
        ["scrot", "-z", "{out}"],
        ["import", "-window", "root", "{out}"],
        ["gnome-screenshot", "-f", "{out}"],
    ):
        fd, candidate_png = tempfile.mkstemp(prefix="novaboard_bg_", suffix=".png")
        os.close(fd)
        try:
            cmd = [c.format(out=candidate_png) for c in cmd_tpl]
            res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3)
            if res.returncode == 0 and os.path.exists(candidate_png) and os.path.getsize(candidate_png) > 100:
                return tk.PhotoImage(file=candidate_png), candidate_png
        except Exception:
            pass
        if os.path.exists(candidate_png):
            try:
                os.remove(candidate_png)
            except Exception:
                pass

    return None, None


def _clear_anim_canvas(canvas: tk.Canvas, bg_item_id):
    """Arka plan ekran görüntüsünü (varsa) koruyarak yalnızca animasyon öğelerini temizler."""
    if bg_item_id:
        for item in canvas.find_all():
            if item != bg_item_id:
                canvas.delete(item)
    else:
        canvas.delete("all")


def _cleanup_tmp_bg(tmp_path):
    if tmp_path and os.path.exists(tmp_path):
        try:
            os.remove(tmp_path)
        except Exception:
            pass


def _rot_pt(x: float, y: float, px: float, py: float, angle_deg: float):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - px, y - py
    return px + dx * ca - dy * sa, py + dx * sa + dy * ca


def _rot_pts(pts, px: float, py: float, angle_deg: float):
    flat = []
    for x, y in pts:
        rx, ry = _rot_pt(x, y, px, py, angle_deg)
        flat.extend([rx, ry])
    return flat


def _draw_detailed_bin(
    canvas: tk.Canvas,
    cx: float,
    cy: float,
    bw: float,
    bh: float,
    ang: float,
    lid_angle: float,
    s: float,
    font_fn,
    shadow_cx: float = None,
    shadow_cy: float = None,
    shadow_scale: float = 1.0,
    show_inner_papers: bool = False,
):
    """
    3B gölgeli, menteşe pimli, kapaklı ve ♻ rozetli Novaboard geri dönüşüm kovası çizer.
    """
    if shadow_cx is not None and shadow_cy is not None and shadow_scale > 0.15:
        shw = (bw * 0.56) * shadow_scale
        shh = int(12 * s) * shadow_scale
        canvas.create_oval(
            shadow_cx - shw, shadow_cy - shh,
            shadow_cx + shw, shadow_cy + shh,
            fill="#020617", outline="",
        )

    hw = bw / 2.0
    hh = bh / 2.0
    top_y = cy - hh + int(22 * s)
    bot_y = cy + hh
    inset = int(20 * s)

    # Kova ağzı koyu iç derinliği
    mouth_local = [
        (cx - hw + int(5 * s), top_y - int(9 * s)),
        (cx + hw - int(5 * s), top_y - int(9 * s)),
        (cx + hw - int(4 * s), top_y + int(12 * s)),
        (cx - hw + int(4 * s), top_y + int(12 * s)),
    ]
    canvas.create_polygon(_rot_pts(mouth_local, cx, cy, ang), fill="#020617", outline="#38bdf8", width=2)

    # Kapak açıkken içteki buruşuk kağıtlar görünür
    if show_inner_papers and lid_angle < -18 and abs(ang) < 115:
        for k, p_col in enumerate(("#f8fafc", "#e2e8f0", "#fdfbf7")):
            px_l = cx - int(32 * s) + k * int(32 * s)
            py_l = top_y + int((k % 2) * 3 * s)
            rx, ry = _rot_pt(px_l, py_l, cx, cy, ang)
            r_p = int(14 * s)
            canvas.create_oval(
                rx - r_p, ry - r_p * 0.72, rx + r_p, ry + r_p * 0.72,
                fill=p_col, outline="#94a3b8", width=1.5,
            )

    # Ana gövde
    body_local = [
        (cx - hw, top_y),
        (cx + hw, top_y),
        (cx + hw - inset, bot_y),
        (cx - hw + inset, bot_y),
    ]
    canvas.create_polygon(_rot_pts(body_local, cx, cy, ang), fill="#0f172a", outline="#38bdf8", width=2.5)

    # Sol parlama şeridi (3B derinlik)
    hi_local = [
        (cx - hw + int(5 * s), top_y + int(6 * s)),
        (cx - hw * 0.42, top_y + int(6 * s)),
        (cx - hw * 0.42 + inset * 0.45, bot_y - int(6 * s)),
        (cx - hw + inset + int(4 * s), bot_y - int(6 * s)),
    ]
    canvas.create_polygon(_rot_pts(hi_local, cx, cy, ang), fill="#1e293b", outline="")

    # Sağ koyu gölge şeridi
    sh_local = [
        (cx + hw * 0.45, top_y + int(6 * s)),
        (cx + hw - int(5 * s), top_y + int(6 * s)),
        (cx + hw - inset - int(4 * s), bot_y - int(6 * s)),
        (cx + hw * 0.45 - inset * 0.45, bot_y - int(6 * s)),
    ]
    canvas.create_polygon(_rot_pts(sh_local, cx, cy, ang), fill="#090e1a", outline="")

    # Yatay kabartma çizgileri
    for ratio in (0.26, 0.52, 0.78):
        ly = top_y + (bot_y - top_y) * ratio
        lx1 = cx - hw + inset * ratio + int(4 * s)
        lx2 = cx + hw - inset * ratio - int(4 * s)
        p1 = _rot_pt(lx1, ly, cx, cy, ang)
        p2 = _rot_pt(lx2, ly, cx, cy, ang)
        canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#334155", width=max(1, int(2 * s)))

    # Üst ağız çerçevesi + parlak hat
    rim_local = [
        (cx - hw - int(5 * s), top_y - int(5 * s)),
        (cx + hw + int(5 * s), top_y - int(5 * s)),
        (cx + hw + int(2 * s), top_y + int(8 * s)),
        (cx - hw - int(2 * s), top_y + int(8 * s)),
    ]
    canvas.create_polygon(_rot_pts(rim_local, cx, cy, ang), fill="#1e293b", outline="#38bdf8", width=2)

    # Dairesel ♻ rozeti + "Novaboard" etiketi
    bcx_r, bcy_r = _rot_pt(cx, cy + int(8 * s), cx, cy, ang)
    badge_r = int(26 * s)
    canvas.create_oval(
        bcx_r - badge_r, bcy_r - badge_r, bcx_r + badge_r, bcy_r + badge_r,
        fill="#082f49", outline="#0284c7", width=1.5,
    )
    canvas.create_text(bcx_r, bcy_r, text="♻", font=font_fn(25, bold=False), fill="#38bdf8", angle=-ang)
    wcx, wcy = _rot_pt(cx, cy + int(47 * s), cx, cy, ang)
    canvas.create_text(wcx, wcy, text="Novaboard", font=font_fn(7), fill="#cbd5e1", angle=-ang)

    # Menteşeli kapak, menteşe pimi ve tutacak sap
    hinge_lx = cx + hw + int(4 * s)
    hinge_ly = top_y - int(6 * s)
    lid_h = int(15 * s)
    lid_local = [
        (cx - hw - int(8 * s), hinge_ly - lid_h),
        (hinge_lx + int(4 * s), hinge_ly - lid_h),
        (hinge_lx + int(4 * s), hinge_ly + int(3 * s)),
        (cx - hw - int(8 * s), hinge_ly + int(3 * s)),
    ]
    knob_local = [
        (cx - int(24 * s), hinge_ly - lid_h - int(10 * s)),
        (cx + int(24 * s), hinge_ly - lid_h - int(10 * s)),
        (cx + int(19 * s), hinge_ly - lid_h),
        (cx - int(19 * s), hinge_ly - lid_h),
    ]
    lid_opened = [_rot_pt(px, py, hinge_lx, hinge_ly, -lid_angle) for px, py in lid_local]
    knob_opened = [_rot_pt(px, py, hinge_lx, hinge_ly, -lid_angle) for px, py in knob_local]
    canvas.create_polygon(_rot_pts(knob_opened, cx, cy, ang), fill="#38bdf8", outline="#0284c7", width=2)
    canvas.create_polygon(_rot_pts(lid_opened, cx, cy, ang), fill="#1e293b", outline="#38bdf8", width=2.5)

    # Menteşe pimi
    hx_w, hy_w = _rot_pt(hinge_lx, hinge_ly - int(2 * s), cx, cy, ang)
    hr = int(5 * s)
    canvas.create_oval(hx_w - hr, hy_w - hr, hx_w + hr, hy_w + hr, fill="#38bdf8", outline="#0f172a", width=1.5)


class NotebookRevealOverlay(ctk.CTkToplevel):
    """
    Novaboard - Kareli Defter Yaprağı ve Çöp Kovası Animasyon Ekranı.
    Öğrenci seçildiğinde tam ekranda dev kareli defter yaprağında öğrencinin adını gösterir.
    Aşamalar: paper_enter -> display -> bin_in -> crumple -> toss -> impact -> bin_out -> kapanış.
    """

    def __init__(self, master, student_name, class_name, sound_player, on_finish=None):
        super().__init__(master)
        self.student_name = student_name
        self.class_name = class_name or "Sınıf"
        self.sound = sound_player
        self.dm = getattr(sound_player, "dm", None)
        self.on_finish = on_finish
        self._is_closing = False
        self._linux_bg_photo = None
        self._linux_bg_tmp = None
        self._bg_item_id = None

        self.paper_style = self.dm.get_setting("paper_style", "Kareli Defter") if self.dm else "Kareli Defter"
        self.badge_text = (
            self.dm.get_setting("paper_badge_text", "Sıradaki Soru")
            if self.dm
            else "Sıradaki Soru"
        ) or "Sıradaki Soru"
        self.school_title = (
            self.dm.get_setting("app_custom_title", "Novaboard") if self.dm else "Novaboard"
        ) or "Novaboard"
        anim_speed_choice = self.dm.get_setting("anim_speed", "Hızlı (Önerilen)") if self.dm else "Hızlı (Önerilen)"
        if anim_speed_choice == "Çok Hızlı":
            self.speed_mul = 0.55
        elif anim_speed_choice == "Normal":
            self.speed_mul = 1.65
        else:
            self.speed_mul = 1.0

        self.overrideredirect(True)
        self.attributes("-topmost", True)

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        self.transparent_key = "#000001"
        if sys.platform == "win32":
            try:
                self.attributes("-transparentcolor", self.transparent_key)
            except Exception:
                pass
        else:
            self._linux_bg_photo, self._linux_bg_tmp = _capture_linux_desktop_bg(self)
            if self._linux_bg_photo is None:
                try:
                    self.attributes("-alpha", 0.28)
                except Exception:
                    pass

        self.geometry(f"{screen_w}x{screen_h}+0+0")
        self.configure(fg_color=self.transparent_key)

        self.canvas = tk.Canvas(self, width=screen_w, height=screen_h, bg=self.transparent_key, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        if self._linux_bg_photo is not None:
            self._bg_item_id = self.canvas.create_image(0, 0, image=self._linux_bg_photo, anchor="nw")
            try:
                self.deiconify()
                self.lift()
                self.attributes("-topmost", True)
            except Exception:
                pass

        self.screen_w = screen_w
        self.screen_h = screen_h
        self.res_scale = max(0.75, min(2.5, min(screen_w / 1920.0, screen_h / 1080.0)))
        self.font_corr = getattr(ctk.ScalingTracker, "font_size_correction", 1.0)

        # Defter boyutları ve hedef konumu (ekran boyutuna göre otomatik oranlanır)
        self.paper_w = int(min(1140 * self.res_scale, max(640 * self.res_scale, screen_w * 0.76)))
        self.paper_h = int(min(680 * self.res_scale, max(420 * self.res_scale, screen_h * 0.68)))
        self.target_paper_x = (screen_w - self.paper_w) // 2
        self.target_paper_y = (screen_h - self.paper_h) // 2
        self.paper_x = self.target_paper_x
        self.paper_y = self.target_paper_y - int(90 * self.res_scale)

        # Çöp kovası boyutları ve hedef konumu (TrashResetOverlay ile birebir aynı kapaklı geri dönüşüm kovası)
        self.bin_w = int(170 * self.res_scale)
        self.bin_h = int(205 * self.res_scale)
        self.bin_target_x = screen_w - self.bin_w - int(85 * self.res_scale)
        self.bin_target_y = screen_h - self.bin_h - int(42 * self.res_scale)
        self.bin_current_y = screen_h + int(80 * self.res_scale)
        self.bin_bounce = 0
        self.bin_shake_x = 0.0
        self.bin_angle = 0.0
        self.lid_angle = 0.0

        self.particles = []
        self._init_particles()
        self.splash_particles = []
        self.impact_ring_r = 0.0
        self.impact_ring_visible = False

        self.phase = "paper_enter"
        self.crumple_factor = 0.0
        self.ball_x = self.target_paper_x + self.paper_w // 2
        self.ball_y = self.target_paper_y + self.paper_h // 2
        self.ball_rot = 0
        self.trail_positions = []

        for key in ("<Escape>", "<space>", "<Return>"):
            self.bind(key, lambda e: self.skip_and_close())
        self.canvas.bind("<Button-1>", lambda e: self.skip_and_close())

        self._draw_scene()
        self.after(20, self._step_paper_enter)

    # =========================================================================
    # PARÇACIK SİSTEMLERİ
    # =========================================================================
    def _init_particles(self):
        cx = self.target_paper_x + self.paper_w // 2
        cy = self.target_paper_y + self.paper_h // 2
        colors = ["#0284c7", "#38bdf8", "#10b981", "#60a5fa", "#34d399", "#6366f1", "#f43f5e"]
        symbols = ["✦", "★", "•", "✦", "✦"]
        self.particles = []
        for _ in range(28):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(50, 280)
            speed = random.uniform(2.5, 6.0)
            self.particles.append({
                "x": cx + dist * 0.25 * math.cos(ang),
                "y": cy + dist * 0.25 * math.sin(ang),
                "vx": math.cos(ang) * speed,
                "vy": math.sin(ang) * speed - 0.5,
                "color": random.choice(colors),
                "char": random.choice(symbols),
                "size": random.randint(9, 16),
                "life": 1.0,
                "decay": random.uniform(0.015, 0.035),
            })

    def _init_splash_particles(self):
        bx = self.bin_target_x + self.bin_w // 2
        by = self.bin_target_y + 18
        colors = ["#38bdf8", "#0284c7", "#4ade80", "#ffffff"]
        self.splash_particles = []
        for _ in range(16):
            ang = random.uniform(math.pi * 1.05, math.pi * 1.95)
            speed = random.uniform(3.5, 7.5)
            self.splash_particles.append({
                "x": bx,
                "y": by,
                "vx": math.cos(ang) * speed,
                "vy": math.sin(ang) * speed,
                "color": random.choice(colors),
                "size": random.randint(10, 15),
                "life": 1.0,
                "char": random.choice(["✦", "★", "•"]),
            })

    def _cfont(self, pt_size: int, bold: bool = True):
        px = max(10, int(round(pt_size * 1.33 * self.res_scale * self.font_corr)))
        family, weight = resolve_family("extrabold" if bold else "regular", current_family(), sys.platform)
        return (family, -px, weight)

    def _draw_particle_list(self, particle_list):
        for p in particle_list:
            if p["life"] > 0:
                self.canvas.create_text(
                    p["x"], p["y"], text=p["char"], font=self._cfont(p["size"], bold=True), fill=p["color"]
                )

    # =========================================================================
    # SAHNE ÇİZİMİ
    # =========================================================================
    def _draw_scene(self):
        _clear_anim_canvas(self.canvas, self._bg_item_id)
        sw = self.screen_w
        s = self.res_scale

        if self.phase in ("paper_enter", "display", "bin_in"):
            self._draw_notebook_paper(self.paper_x, self.paper_y, self.paper_w, self.paper_h)
        elif self.phase == "crumple":
            self._draw_crumpling_paper()
        elif self.phase in ("toss", "impact", "bin_out"):
            self._draw_paper_ball(self.ball_x, self.ball_y, self.ball_rot)

        if self.phase in ("paper_enter", "display"):
            self._draw_particle_list(self.particles)

        if self.phase in ("bin_in", "crumple", "toss", "impact", "bin_out"):
            self._draw_trash_bin(self.bin_target_x + self.bin_shake_x, self.bin_current_y + self.bin_bounce, self.bin_w, self.bin_h)

        if self.phase == "impact" and self.impact_ring_visible and self.impact_ring_r > 2:
            rx = self.bin_target_x + self.bin_w / 2.0
            ry = self.bin_target_y + int(18 * s)
            rr = self.impact_ring_r
            self.canvas.create_oval(
                rx - rr, ry - rr * 0.42, rx + rr, ry + rr * 0.42,
                outline="#38bdf8", width=max(1, int(2.5 * s)),
            )

        if self.phase in ("impact", "bin_out") and self.splash_particles:
            self._draw_particle_list(self.splash_particles)

        # Sağ üst köşe atlama butonu
        btn_w, btn_h = int(190 * s), int(34 * s)
        bx1, by1 = sw - btn_w - int(20 * s), int(16 * s)
        self.canvas.create_rectangle(bx1, by1, bx1 + btn_w, by1 + btn_h, fill="#1F2A37", outline="#1F2A37", width=1.5)
        self.canvas.create_text(bx1 + btn_w // 2, by1 + btn_h // 2, text="Geç  (Esc)", font=self._cfont(10), fill="#FBF7EF")

    def _draw_notebook_paper(self, px, py, pw, ph):
        px, py, pw, ph = int(px), int(py), int(pw), int(ph)
        s = self.res_scale
        is_dark_paper = self.paper_style == "Koyu Kara Tahta"
        paper_bg = "#0f172a" if is_dark_paper else "#fdfcf7"
        paper_border = "#334155" if is_dark_paper else "#cbd5e1"
        line_col = "#1e293b" if is_dark_paper else "#e2e8f0"
        name_col = "#f8fafc" if is_dark_paper else "#0f172a"
        shadow_col = "#334155" if is_dark_paper else "#94a3b8"
        fold_bg = "#1e293b" if is_dark_paper else "#e2e8f0"
        fold_line = "#475569" if is_dark_paper else "#94a3b8"

        # Çok katmanlı alttaki defter sayfaları ve gölge
        for off_x, off_y, col in [(18, 18, "#0f172a"), (13, 13, "#1e293b"), (8, 8, "#334155"), (4, 4, "#64748b")]:
            ox, oy = int(off_x * s), int(off_y * s)
            self.canvas.create_rectangle(px + ox, py + oy, px + pw + ox, py + ph + oy, fill=col, outline="")

        # Kıvrılmış sağ-alt köşeli ana sayfa gövdesi
        curl = int(34 * s)
        page_poly = [
            px, py,
            px + pw, py,
            px + pw, py + ph - curl,
            px + pw - curl, py + ph,
            px, py + ph,
        ]
        self.canvas.create_polygon(page_poly, fill=paper_bg, outline=paper_border, width=2)
        # Kıvrık köşe üçgeni + iç gölgesi
        self.canvas.create_polygon(
            px + pw, py + ph - curl,
            px + pw - curl, py + ph,
            px + pw - curl, py + ph - curl,
            fill=fold_bg, outline=fold_line, width=1.5,
        )

        # Metalik spiral halkalar (çift kavisli tel görünümü)
        hole_fill = self.transparent_key if sys.platform == "win32" else ""
        for hy in (py + int(85 * s), py + ph // 2, py + ph - int(85 * s)):
            hx1, hy1 = px + int(22 * s), hy - int(12 * s)
            hx2, hy2 = px + int(48 * s), hy + int(12 * s)
            self.canvas.create_oval(hx1, hy1, hx2, hy2, fill=hole_fill, outline="#94a3b8", width=2)
            self.canvas.create_arc(
                px - int(10 * s), hy - int(11 * s), px + int(36 * s), hy + int(11 * s),
                start=30, extent=300, style="arc", outline="#475569", width=max(2, int(4 * s)),
            )
            self.canvas.create_arc(
                px - int(8 * s), hy - int(9 * s), px + int(34 * s), hy + int(9 * s),
                start=45, extent=250, style="arc", outline="#cbd5e1", width=max(1, int(1.8 * s)),
            )

        self.canvas.create_line(
            px + int(58 * s), py + int(10 * s), px + int(58 * s), py + ph - int(10 * s),
            fill="#94a3b8", dash=(4, 5), width=1.5,
        )

        margin_x = px + int(76 * s)
        self.canvas.create_line(margin_x, py, margin_x, py + ph, fill="#ef4444", width=2.5)
        self.canvas.create_line(margin_x + int(3 * s), py, margin_x + int(3 * s), py + ph, fill="#fca5a5", width=1.0)

        grid_step = max(16, int(24 * s))
        if self.paper_style == "Kareli Defter":
            for gx in range(margin_x + grid_step, px + pw - int(12 * s), grid_step):
                self.canvas.create_line(gx, py + int(14 * s), gx, py + ph - int(14 * s), fill=line_col, width=1)
            for gy in range(py + int(26 * s), py + ph - int(14 * s), grid_step):
                self.canvas.create_line(margin_x, gy, px + pw - int(12 * s), gy, fill=line_col, width=1)
        elif self.paper_style == "Çizgili Defter":
            line_step = max(22, int(32 * s))
            for gy in range(py + int(36 * s), py + ph - int(14 * s), line_step):
                self.canvas.create_line(margin_x, gy, px + pw - int(12 * s), gy, fill="#93c5fd", width=1)

        today_str = datetime.now().strftime("%d.%m.%Y")
        self.canvas.create_text(
            px + pw - int(24 * s), py + int(22 * s), text=f"{self.class_name}  ·  {today_str}",
            font=self._cfont(10), fill="#94a3b8" if is_dark_paper else "#64748b", anchor="e",
        )
        self.canvas.create_text(
            margin_x + int(16 * s), py + int(22 * s), text=f"{self.school_title}",
            font=self._cfont(9), fill="#94a3b8", anchor="w",
        )

        name_center_x = (margin_x + px + pw) // 2
        name_center_y = py + (ph // 2) - int(18 * s)
        name_len = len(self.student_name)
        font_size = 54 if name_len <= 12 else (42 if name_len <= 20 else 32)

        self.canvas.create_text(
            name_center_x + 2, name_center_y + 2, text=self.student_name,
            font=self._cfont(font_size), fill=shadow_col,
        )
        self.canvas.create_text(
            name_center_x, name_center_y, text=self.student_name,
            font=self._cfont(font_size), fill=name_col,
        )

        # İsim altında ince dekoratif vurgu çizgisi
        ul_w = min(int(pw * 0.42), max(int(120 * s), int(name_len * 14 * s)))
        ul_y = name_center_y + int((font_size // 2 + 12) * s)
        self.canvas.create_line(
            name_center_x - ul_w, ul_y, name_center_x + ul_w, ul_y,
            fill="#C8461F", width=max(2, int(3 * s)), capstyle="round",
        )

        badge_y = ul_y + int(34 * s)
        bw_half = max(int(180 * s), int(len(self.badge_text) * 5.4 * s))
        bh_half = int(17 * s)
        self.canvas.create_rectangle(
            name_center_x - bw_half + int(3 * s), badge_y - bh_half + int(3 * s),
            name_center_x + bw_half + int(3 * s), badge_y + bh_half + int(3 * s),
            fill="#14293F", outline="",
        )
        self.canvas.create_rectangle(
            name_center_x - bw_half, badge_y - bh_half, name_center_x + bw_half, badge_y + bh_half,
            fill="#1F3A5F", outline="#1F3A5F", width=2,
        )
        self.canvas.create_text(
            name_center_x, badge_y, text=self.badge_text,
            font=self._cfont(11), fill="#ffffff",
        )

    def _draw_crumpling_paper(self):
        f = self.crumple_factor
        cx = self.target_paper_x + self.paper_w // 2
        cy = self.target_paper_y + self.paper_h // 2
        cur_w = self.paper_w * (1.0 - f * 0.88)
        cur_h = self.paper_h * (1.0 - f * 0.88)

        jx = math.sin(f * 20) * 9 * (1.0 - f)
        jy = math.cos(f * 18) * 7 * (1.0 - f)

        # 8 köşeli dinamik origami buruşma çokgeni
        ring = []
        base_angles = [225, 270, 315, 0, 45, 90, 135, 180]
        for idx, deg in enumerate(base_angles):
            rad = math.radians(deg + f * 35)
            rx = (cur_w * 0.5) * (0.88 + 0.16 * math.sin(f * 9 + idx * 1.4))
            ry = (cur_h * 0.5) * (0.88 + 0.16 * math.cos(f * 8 + idx * 1.7))
            ring.append((cx + rx * math.cos(rad) + jx, cy + ry * math.sin(rad) + jy))

        shades = ["#f8fafc", "#f1f5f9", "#e2e8f0", "#cbd5e1", "#f8fafc", "#e2e8f0", "#cbd5e1", "#f1f5f9"]
        for i in range(len(ring)):
            a = ring[i]
            b = ring[(i + 1) % len(ring)]
            self.canvas.create_polygon(
                a[0], a[1], b[0], b[1], cx, cy,
                fill=shades[i], outline="#94a3b8", width=1.4,
            )

        if f > 0.12:
            for pt in ring[::2]:
                self.canvas.create_line(pt[0], pt[1], cx, cy, fill="#64748b", width=1.8)
            self.canvas.create_line(cx - cur_w * 0.25, cy - cur_h * 0.18, cx + cur_w * 0.25, cy + cur_h * 0.18, fill="#ef4444", width=2)
            self.canvas.create_line(cx - cur_w * 0.22, cy + cur_h * 0.14, cx + cur_w * 0.22, cy - cur_h * 0.14, fill="#38bdf8", width=1.5)

    def _draw_paper_ball(self, x, y, rot):
        s = self.res_scale
        r = int(34 * s)
        if self.phase == "toss" and self.trail_positions:
            trail_cols = ["#1e293b", "#0369a1", "#0284c7", "#38bdf8", "#7dd3fc"]
            n_tr = len(self.trail_positions)
            for idx, (tx, ty, _trot) in enumerate(self.trail_positions):
                frac = (idx + 1) / float(max(1, n_tr))
                alpha_r = max(4, int(r * (0.28 + 0.45 * frac)))
                col = trail_cols[min(len(trail_cols) - 1, idx)]
                self.canvas.create_oval(tx - alpha_r, ty - alpha_r, tx + alpha_r, ty + alpha_r, fill=col, outline="")

        points = []
        for i in range(14):
            ang = math.radians(rot + i * (360.0 / 14.0))
            rad = r + (int(7 * s) if i % 2 == 0 else -int(5 * s)) + (int(3 * s) if i % 3 == 0 else 0)
            points.extend([x + rad * math.cos(ang), y + rad * math.sin(ang)])

        self.canvas.create_oval(x - r + int(6 * s), y - r + int(8 * s), x + r + int(6 * s), y + r + int(8 * s), fill="#020617", outline="")
        self.canvas.create_polygon(points, fill="#fdfbf7", outline="#94a3b8", width=2)
        self.canvas.create_oval(x - r * 0.6, y - r * 0.6, x + r * 0.25, y + r * 0.25, fill="#ffffff", outline="")

        for k in range(6):
            ang1 = math.radians(rot + k * 60)
            ang2 = math.radians(rot + k * 60 + 30)
            self.canvas.create_line(x, y, x + (r - 6) * math.cos(ang1), y + (r - 6) * math.sin(ang1), fill="#cbd5e1", width=2)
            self.canvas.create_line(
                x + 6 * math.cos(ang2), y + 6 * math.sin(ang2),
                x + (r - 10) * math.cos(ang2), y + (r - 10) * math.sin(ang2),
                fill="#38bdf8" if k % 2 == 0 else "#f87171", width=1.6,
            )

    def _draw_trash_bin(self, bx, by, bw, bh):
        s = self.res_scale
        cx = bx + bw / 2.0
        cy = by + bh / 2.0
        _draw_detailed_bin(
            canvas=self.canvas,
            cx=cx,
            cy=cy,
            bw=bw,
            bh=bh,
            ang=self.bin_angle,
            lid_angle=self.lid_angle,
            s=s,
            font_fn=self._cfont,
            shadow_cx=self.bin_target_x + bw / 2.0,
            shadow_cy=self.bin_target_y + bh,
            shadow_scale=1.0,
            show_inner_papers=False,
        )

    # =========================================================================
    # ANİMASYON AŞAMALARI
    # =========================================================================
    def _run_frames(self, total_frames, delay_ms, on_frame, on_done):
        """Ortak kare zamanlayıcısı: her karede on_frame(step, progress) çağırır ve sahneyi yeniler."""
        step = 0

        def _tick():
            nonlocal step
            if self._is_closing:
                return
            step += 1
            on_frame(step, step / total_frames)
            self._draw_scene()
            if step < total_frames:
                self.after(delay_ms, _tick)
            else:
                on_done()

        _tick()

    def _step_paper_enter(self):
        start_y = self.target_paper_y - 80

        def _frame(_step, progress):
            eased = 1.0 - math.pow(1.0 - progress, 3)
            bounce = math.sin(progress * math.pi) * 8 * (1.0 - progress)
            self.paper_y = start_y + eased * (self.target_paper_y - start_y) - bounce
            for p in self.particles:
                p["x"] += p["vx"] * 1.6
                p["y"] += p["vy"] * 1.6
                p["life"] = max(0.0, p["life"] - p["decay"] * 1.6)

        def _done():
            self.paper_y = self.target_paper_y
            self.phase = "display"
            self.after(int(750 * self.speed_mul), self._step_bin_slide_up)

        self._run_frames(max(4, int(9 * self.speed_mul)), 14, _frame, _done)

    def _step_bin_slide_up(self):
        if self._is_closing:
            return
        self.phase = "bin_in"
        start_y = self.screen_h + 80

        def _frame(_step, progress):
            # Hafif yaylanmalı (ease-out-back) giriş
            t = progress - 1.0
            c1 = 1.7
            eased = 1.0 + (c1 + 1.0) * (t ** 3) + c1 * (t ** 2)
            self.bin_current_y = start_y - eased * (start_y - self.bin_target_y)

        def _done():
            self.bin_current_y = self.bin_target_y
            self.after(35, self._step_crumple_paper)

        self._run_frames(8, 14, _frame, _done)

    def _step_crumple_paper(self):
        if self._is_closing:
            return
        self.phase = "crumple"
        self.sound.play_crumple()

        def _frame(_step, progress):
            self.crumple_factor = progress
            # Kağıt buruşturulurken kapak hafif taşmalı olarak açılır
            eased = 1.0 - (1.0 - progress) ** 2
            overshoot = math.sin(progress * math.pi) * 7.0
            self.lid_angle = -115.0 * eased - overshoot

        def _done():
            self.crumple_factor = 1.0
            self.lid_angle = -115.0
            self.after(25, self._step_toss_ball)

        self._run_frames(9, 14, _frame, _done)

    def _step_toss_ball(self):
        if self._is_closing:
            return
        self.phase = "toss"
        start_x = self.target_paper_x + self.paper_w // 2
        start_y = self.target_paper_y + self.paper_h // 2
        target_x = self.bin_target_x + self.bin_w // 2
        target_y = self.bin_target_y + int(22 * self.res_scale)
        self.trail_positions = []

        def _frame(_step, t):
            self.trail_positions.append((self.ball_x, self.ball_y, self.ball_rot))
            if len(self.trail_positions) > 5:
                self.trail_positions.pop(0)
            self.ball_x = start_x + (target_x - start_x) * t
            self.ball_y = start_y + (target_y - start_y) * t - int(245 * self.res_scale) * math.sin(math.pi * t)
            self.ball_rot = int(t * 780)

        def _done():
            self.sound.play_trash_swish()
            self._step_basket_impact()

        self._run_frames(11, 14, _frame, _done)

    def _step_basket_impact(self):
        if self._is_closing:
            return
        self.phase = "impact"
        self.ball_y = self.screen_h + 200
        self.impact_ring_visible = True
        self.impact_ring_r = 10.0
        self._init_splash_particles()

        total_frames = 15
        idx = 0
        s = self.res_scale

        def _bounce():
            nonlocal idx
            if self._is_closing:
                return
            idx += 1
            p = idx / float(total_frames)

            self.impact_ring_r = (16.0 + p * 85.0) * s
            self.impact_ring_visible = p < 0.72

            for sp in self.splash_particles:
                sp["x"] += sp["vx"] * 1.6
                sp["y"] += sp["vy"] * 1.6
                sp["vy"] += 0.65
                sp["life"] -= 0.14

            # İlk bölümde kapak hızla kapanır ve minik bir sekme yapar
            if p <= 0.42:
                lid_t = p / 0.42
                self.lid_angle = -115.0 * (1.0 - lid_t ** 2)
            elif p <= 0.60:
                sub = (p - 0.42) / 0.18
                self.lid_angle = -10.0 * math.sin(sub * math.pi)
            else:
                self.lid_angle = 0.0

            decay = max(0.0, 1.0 - p)
            self.bin_bounce = int(math.sin(idx * 1.6) * 13 * s * decay)
            self.bin_shake_x = math.sin(idx * 2.1) * 9.5 * s * decay
            self.bin_angle = math.sin(idx * 1.9) * 11.0 * decay

            self._draw_scene()

            if idx < total_frames:
                self.after(15, _bounce)
            else:
                self.lid_angle = 0.0
                self.bin_bounce = 0
                self.bin_shake_x = 0.0
                self.bin_angle = 0.0
                self.impact_ring_visible = False
                self.after(85, self._step_bin_slide_down)

        _bounce()

    def _step_bin_slide_down(self):
        if self._is_closing:
            return
        self.phase = "bin_out"
        start_y = self.bin_target_y

        def _frame(_step, progress):
            self.bin_current_y = start_y + (progress ** 2) * (self.screen_h + 80 - start_y)

        self._run_frames(6, 14, _frame, self.skip_and_close)

    def skip_and_close(self):
        if self._is_closing:
            return
        self._is_closing = True
        try:
            self.destroy()
        except Exception:
            pass
        _cleanup_tmp_bg(self._linux_bg_tmp)
        self._linux_bg_tmp = None
        if self.on_finish:
            try:
                self.on_finish()
            except Exception:
                pass


class TrashResetOverlay(ctk.CTkToplevel):
    """
    Novaboard - Tur Sıfırlama / Yenileme Çöp Kovası Boşaltma Animasyonu.
    Akış:
      1. Sağ alttaki Novaboard çöp kovası (kapağı kapalı) ve solda büyük çöplük konteyneri sahneye girer.
      2. Bir el uzanıp çöp kovasının kapağını açar.
      3. El kovayı kavrayıp havaya kaldırır, çöplüğün üzerine getirir ve ters çevirir.
      4. Buruşturulmuş kağıt topları çöplüğün içine dökülür.
      5. El kovayı düzeltip sağ alttaki yerine geri koyar, kapağını kapatır.
      6. Çöp kovası ve çöplük aşağıdan ekran dışına çekilir.
    """

    def __init__(self, master, picked_students, sound_player, on_finish=None):
        super().__init__(master)
        self.picked_students = list(picked_students or [])
        self.sound = sound_player
        self.on_finish = on_finish
        self._is_closing = False
        self._linux_bg_photo = None
        self._linux_bg_tmp = None
        self._bg_item_id = None

        self.overrideredirect(True)
        self.attributes("-topmost", True)

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        self.transparent_key = "#000001"
        if sys.platform == "win32":
            try:
                self.attributes("-transparentcolor", self.transparent_key)
            except Exception:
                pass
        else:
            self._linux_bg_photo, self._linux_bg_tmp = _capture_linux_desktop_bg(self)
            if self._linux_bg_photo is None:
                try:
                    self.attributes("-alpha", 0.25)
                except Exception:
                    pass

        self.geometry(f"{screen_w}x{screen_h}+0+0")
        self.configure(fg_color=self.transparent_key)

        self.canvas = tk.Canvas(self, width=screen_w, height=screen_h, bg=self.transparent_key, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        if self._linux_bg_photo is not None:
            self._bg_item_id = self.canvas.create_image(0, 0, image=self._linux_bg_photo, anchor="nw")
            try:
                self.deiconify()
                self.lift()
                self.attributes("-topmost", True)
            except Exception:
                pass

        self.screen_w = screen_w
        self.screen_h = screen_h
        self.res_scale = max(0.75, min(2.5, min(screen_w / 1920.0, screen_h / 1080.0)))
        self.font_corr = getattr(ctk.ScalingTracker, "font_size_correction", 1.0)
        s = self.res_scale

        # Sağ alttaki Novaboard çöp kovası konumu ve boyutları (NotebookRevealOverlay ile uyumlu sağ alt konum)
        self.bin_w = int(170 * s)
        self.bin_h = int(205 * s)
        self.bin_home_x = screen_w - self.bin_w - int(85 * s)
        self.bin_home_y = screen_h - self.bin_h - int(42 * s)
        self.bin_cx = self.bin_home_x + self.bin_w / 2.0
        self.bin_cy = screen_h + self.bin_h
        self.bin_angle = 0.0        # 0 = dik, -150 = sola/çöplüğe doğru ters çevrilmiş
        self.lid_angle = 0.0        # 0 = kapalı, -115 = sağ menteşeden açılmış

        # Sol/orta-alt büyük çöplük (konteyner) konumu ve boyutları
        self.dump_w = int(310 * s)
        self.dump_h = int(235 * s)
        self.dump_x = max(int(120 * s), self.bin_home_x - int(460 * s))
        self.dump_target_y = screen_h - self.dump_h - int(35 * s)
        self.dump_y = screen_h + self.dump_h
        self.dump_bounce = 0.0
        self.dump_fill_level = 0.0

        # El animasyon durumu
        self.hand_visible = False
        self.hand_x = float(screen_w + int(120 * s))
        self.hand_y = float(-int(80 * s))
        self.hand_grip_closed = False

        # Dökülecek kağıt topları ve efekt parçacıkları
        self.balls = []
        self.sparkles = []
        self.done_badge_visible = False
        self._init_balls()

        for key in ("<Escape>", "<space>", "<Return>"):
            self.bind(key, lambda _e: self.skip_and_close())
        self.canvas.bind("<Button-1>", lambda _e: self.skip_and_close())

        self._step_enter()

    def _cfont(self, pt_size: int, bold: bool = True):
        px = max(10, int(round(pt_size * 1.33 * self.res_scale * self.font_corr)))
        family, weight = resolve_family("extrabold" if bold else "regular", current_family(), sys.platform)
        return (family, -px, weight)

    def _init_balls(self):
        s = self.res_scale
        count = max(12, min(24, len(self.picked_students) if self.picked_students else 15))
        for i in range(count):
            label = self.picked_students[i % len(self.picked_students)] if self.picked_students else ""
            if len(label) > 12:
                label = label[:10] + ".."
            self.balls.append({
                "x": 0.0,
                "y": 0.0,
                "vx": random.uniform(-2.8, 1.8) * s,
                "vy": random.uniform(2.0, 5.5) * s,
                "rot": random.uniform(0, 360),
                "vrot": random.uniform(-20, 20),
                "scale": random.uniform(0.82, 1.1),
                "delay": i * 1,
                "spawned": False,
                "settled": False,
                "label": label,
            })

    def _draw_dumpster(self):
        s = self.res_scale
        dx = self.dump_x
        dy = self.dump_y + self.dump_bounce
        dw = self.dump_w
        dh = self.dump_h

        # Zemin gölgesi
        self.canvas.create_oval(
            dx - int(22 * s), self.dump_target_y + dh - int(14 * s),
            dx + dw + int(22 * s), self.dump_target_y + dh + int(20 * s),
            fill="#020617", outline="",
        )

        # Tekerlek ayakları ve lastik tekerlekler
        wheel_r = int(17 * s)
        for wx in (dx + int(42 * s), dx + dw - int(42 * s)):
            wy = dy + dh - wheel_r // 2
            self.canvas.create_rectangle(
                wx - int(8 * s), dy + dh - int(22 * s),
                wx + int(8 * s), wy,
                fill="#334155", outline="#64748b", width=1.5,
            )
            self.canvas.create_oval(wx - wheel_r, wy - wheel_r, wx + wheel_r, wy + wheel_r, fill="#0f172a", outline="#64748b", width=3)
            self.canvas.create_oval(wx - wheel_r * 0.45, wy - wheel_r * 0.45, wx + wheel_r * 0.45, wy + wheel_r * 0.45, fill="#94a3b8", outline="")

        # Çöplüğün koyu iç boşluğu (üstten görünen derinlik)
        inset = int(20 * s)
        mouth_h = int(34 * s)
        self.canvas.create_oval(
            dx + int(4 * s), dy + int(10 * s),
            dx + dw - int(4 * s), dy + mouth_h + int(12 * s),
            fill="#090d16", outline="#065f46", width=2,
        )

        # Döküldükçe yükselen renkli/kağıt yığını (çöplük içi)
        if self.dump_fill_level > 0.05:
            pile_h = int(min(28 * s, self.dump_fill_level * 28 * s))
            pile_cols = ("#fdfbf7", "#f1f5f9", "#e2e8f0")
            for k in range(int(4 + self.dump_fill_level * 8)):
                px = dx + int(40 * s) + ((k * 37) % int(dw - 80 * s))
                py = dy + int(34 * s) - (k % 3) * int(4 * s) - pile_h // 3
                pr = int(15 * s)
                self.canvas.create_oval(
                    px - pr, py - pr * 0.65, px + pr, py + pr * 0.65,
                    fill=pile_cols[k % len(pile_cols)], outline="#94a3b8", width=1.5,
                )

        # Arkaya açılmış büyük çöplük kapağı ve destek kolu
        lid_pts = [
            dx - int(6 * s), dy + int(22 * s),
            dx - int(32 * s), dy - int(44 * s),
            dx + dw * 0.64, dy - int(56 * s),
            dx + dw * 0.74, dy + int(14 * s),
        ]
        self.canvas.create_polygon(lid_pts, fill="#064e3b", outline="#10b981", width=2.5)
        self.canvas.create_line(
            dx + int(8 * s), dy + int(18 * s), dx - int(18 * s), dy - int(36 * s),
            fill="#34d399", width=max(2, int(3 * s)),
        )

        # Ana yeşil/zümrüt çöplük konteyner gövdesi
        body_pts = [
            dx, dy + int(28 * s),
            dx + dw, dy + int(28 * s),
            dx + dw - inset, dy + dh - int(14 * s),
            dx + inset, dy + dh - int(14 * s),
        ]
        self.canvas.create_polygon(body_pts, fill="#065f46", outline="#34d399", width=2.5)

        # 3B yan ışık ve gölge şeritleri
        self.canvas.create_polygon([
            dx + int(4 * s), dy + int(34 * s),
            dx + dw * 0.28, dy + int(34 * s),
            dx + dw * 0.28 + inset * 0.35, dy + dh - int(18 * s),
            dx + inset + int(4 * s), dy + dh - int(18 * s),
        ], fill="#047857", outline="")
        self.canvas.create_polygon([
            dx + dw * 0.72, dy + int(34 * s),
            dx + dw - int(4 * s), dy + int(34 * s),
            dx + dw - inset - int(4 * s), dy + dh - int(18 * s),
            dx + dw * 0.72 - inset * 0.35, dy + dh - int(18 * s),
        ], fill="#064e3b", outline="")

        # Üst kalın konteyner çerçeve dudağı ve perçinler
        self.canvas.create_rectangle(
            dx - int(8 * s), dy + int(20 * s),
            dx + dw + int(8 * s), dy + int(38 * s),
            fill="#047857", outline="#6ee7b7", width=2,
        )
        for rv_r in (0.06, 0.50, 0.94):
            rx_v = dx - int(8 * s) + (dw + int(16 * s)) * rv_r
            ry_v = dy + int(29 * s)
            self.canvas.create_oval(rx_v - int(2.5 * s), ry_v - int(2.5 * s), rx_v + int(2.5 * s), ry_v + int(2.5 * s), fill="#a7f3d0", outline="")

        # Konteyner oluk çizgileri
        for rx_ratio in (0.25, 0.50, 0.75):
            rx = dx + dw * rx_ratio
            self.canvas.create_line(
                rx, dy + int(46 * s), rx, dy + dh - int(26 * s),
                fill="#022c22", width=max(2, int(4 * s)),
            )

        # Etiket plakası: "Çöp kutusu" / "Sıra yenileniyor"
        px1, py1 = dx + int(46 * s), dy + int(dh * 0.44)
        px2, py2 = dx + dw - int(46 * s), dy + int(dh * 0.80)
        self.canvas.create_rectangle(px1, py1, px2, py2, fill="#022c22", outline="#34d399", width=1.5)
        self.canvas.create_text(
            dx + dw // 2, dy + dh * 0.56,
            text="♻ Çöp kutusu", font=self._cfont(16, bold=True), fill="#ecfdf5",
        )
        self.canvas.create_text(
            dx + dw // 2, dy + dh * 0.72,
            text="Sıra yenileniyor", font=self._cfont(9, bold=True), fill="#6ee7b7",
        )

        # Döküm sonrası yüzen onay rozeti
        if self.done_badge_visible:
            bx1, by1 = dx + int(34 * s), dy - int(86 * s)
            bx2, by2 = dx + dw - int(34 * s), dy - int(48 * s)
            self.canvas.create_rectangle(bx1, by1, bx2, by2, fill="#1F3A5F", outline="#1F3A5F", width=2)
            self.canvas.create_text(
                (bx1 + bx2) / 2.0, (by1 + by2) / 2.0,
                text="Liste yenilendi", font=self._cfont(12, bold=True), fill="#ffffff",
            )

    def _draw_small_bin(self):
        s = self.res_scale
        cx, cy = self.bin_cx, self.bin_cy
        bw, bh = self.bin_w, self.bin_h
        home_cx = self.bin_home_x + bw / 2.0
        home_cy = self.bin_home_y + bh / 2.0
        dist_from_home = math.hypot(cx - home_cx, cy - home_cy)
        sh_scale = max(0.0, 1.0 - dist_from_home / float(max(1, int(360 * s))))
        _draw_detailed_bin(
            canvas=self.canvas,
            cx=cx,
            cy=cy,
            bw=bw,
            bh=bh,
            ang=self.bin_angle,
            lid_angle=self.lid_angle,
            s=s,
            font_fn=self._cfont,
            shadow_cx=home_cx,
            shadow_cy=self.bin_home_y + bh,
            shadow_scale=sh_scale,
            show_inner_papers=True,
        )

    def _draw_hand(self):
        if not self.hand_visible:
            return
        s = self.res_scale
        hx, hy = self.hand_x, self.hand_y

        # Kol ve ceket manşeti (sağ-üstten uzanır)
        arm_end_x = hx + int(280 * s)
        arm_end_y = hy - int(245 * s)
        self.canvas.create_line(
            hx + int(28 * s), hy - int(18 * s), arm_end_x, arm_end_y,
            fill="#065f46", width=int(50 * s), capstyle="round",
        )
        self.canvas.create_line(
            hx + int(28 * s), hy - int(18 * s), arm_end_x, arm_end_y,
            fill="#059669", width=int(40 * s), capstyle="round",
        )
        # Saat / bilek şeridi + beyaz gömlek manşeti
        self.canvas.create_line(
            hx + int(18 * s), hy - int(12 * s), hx + int(46 * s), hy - int(38 * s),
            fill="#f8fafc", width=int(42 * s), capstyle="round",
        )
        self.canvas.create_line(
            hx + int(12 * s), hy - int(7 * s), hx + int(20 * s), hy - int(15 * s),
            fill="#38bdf8", width=int(36 * s), capstyle="round",
        )

        # Avuç içi
        palm_r = int(26 * s)
        self.canvas.create_oval(
            hx - palm_r, hy - palm_r * 0.85,
            hx + palm_r, hy + palm_r * 0.85,
            fill="#f5cba7", outline="#a06d46", width=2.5,
        )

        # Parmaklar (kavramış veya uzanan görünüm)
        if self.hand_grip_closed:
            for f_off in (-15, -5, 5, 15):
                fx = hx + int(f_off * s)
                fy = hy + int(12 * s)
                self.canvas.create_oval(
                    fx - int(6 * s), fy - int(10 * s), fx + int(6 * s), fy + int(13 * s),
                    fill="#eab88f", outline="#a06d46", width=2,
                )
            # Başparmak
            self.canvas.create_oval(
                hx - int(27 * s), hy - int(4 * s), hx - int(8 * s), hy + int(14 * s),
                fill="#f5cba7", outline="#a06d46", width=2,
            )
        else:
            for f_off in (-15, -5, 5, 15):
                fx = hx + int(f_off * s)
                fy = hy + int(16 * s)
                self.canvas.create_oval(
                    fx - int(5.5 * s), fy - int(12 * s), fx + int(5.5 * s), fy + int(15 * s),
                    fill="#f5cba7", outline="#a06d46", width=2,
                )
            self.canvas.create_oval(
                hx - int(28 * s), hy - int(2 * s), hx - int(10 * s), hy + int(15 * s),
                fill="#f5cba7", outline="#a06d46", width=2,
            )

    def _draw_paper_ball(self, b):
        if not b["spawned"] or b["settled"]:
            return
        s = self.res_scale * b["scale"]
        r = max(5, int(19 * s))
        x, y, rot = b["x"], b["y"], b["rot"]

        points = []
        for i in range(12):
            ang = math.radians(rot + i * 30)
            rad = r + (int(4 * s) if i % 2 == 0 else -int(3 * s))
            points.extend([x + rad * math.cos(ang), y + rad * math.sin(ang)])

        self.canvas.create_polygon(points, fill="#fdfbf7", outline="#94a3b8", width=1.5)
        self.canvas.create_line(x - r * 0.45, y - r * 0.2, x + r * 0.45, y + r * 0.25, fill="#ef4444", width=1.5)
        self.canvas.create_line(x - r * 0.35, y + r * 0.3, x + r * 0.35, y - r * 0.25, fill="#38bdf8", width=1.2)
        if b["label"]:
            self.canvas.create_text(x, y - r - int(9 * s), text=b["label"], font=self._cfont(8), fill="#38bdf8")

    def _draw_scene(self):
        _clear_anim_canvas(self.canvas, self._bg_item_id)

        # Önce dökülen kağıtlar (çöplüğün içine düşer gibi görünmesi için konteyner arkasında)
        for b in self.balls:
            self._draw_paper_ball(b)

        # Soldaki büyük çöplük konteyneri
        self._draw_dumpster()

        # Küçük Novaboard çöp kovası
        self._draw_small_bin()

        # Parıltı efektleri
        for sp in self.sparkles:
            if sp["life"] > 0:
                self.canvas.create_text(
                    sp["x"], sp["y"], text=sp["char"], font=self._cfont(sp["size"]), fill=sp["color"]
                )

        # El en üstte
        self._draw_hand()

    def _animate_frames(self, total_frames: int, delay_ms: int, on_frame, on_done):
        step = 0

        def _tick():
            nonlocal step
            if self._is_closing:
                return
            step += 1
            on_frame(step, step / float(total_frames))
            self._draw_scene()
            if step < total_frames:
                self.after(delay_ms, _tick)
            else:
                on_done()

        _tick()

    def _bin_knob_world_pos(self):
        s = self.res_scale
        cx, cy = self.bin_cx, self.bin_cy
        hw, hh = self.bin_w / 2.0, self.bin_h / 2.0
        top_y = cy - hh + int(22 * s)
        hinge_lx = cx + hw + int(4 * s)
        hinge_ly = top_y - int(6 * s)
        knob_lx, knob_ly = cx, hinge_ly - int(18 * s)
        ox, oy = _rot_pt(knob_lx, knob_ly, hinge_lx, hinge_ly, -self.lid_angle)
        return _rot_pt(ox, oy, cx, cy, self.bin_angle)

    def _bin_rim_handle_pos(self):
        s = self.res_scale
        cx, cy = self.bin_cx, self.bin_cy
        rx = cx + self.bin_w * 0.36
        ry = cy - self.bin_h * 0.32
        return _rot_pt(rx, ry, cx, cy, self.bin_angle)

    def _step_enter(self):
        s = self.res_scale
        bin_start_y = self.screen_h + self.bin_h + int(40 * s)
        bin_end_cy = self.bin_home_y + self.bin_h / 2.0
        dump_start_y = self.screen_h + self.dump_h + int(40 * s)

        def _frame(_st, p):
            e = 1.0 - (1.0 - p) ** 2
            self.bin_cx = self.bin_home_x + self.bin_w / 2.0
            self.bin_cy = bin_start_y - e * (bin_start_y - bin_end_cy)
            self.dump_y = dump_start_y - e * (dump_start_y - self.dump_target_y)

        self._animate_frames(8, 16, _frame, self._step_hand_open_lid)

    def _step_hand_open_lid(self):
        self.hand_visible = True
        self.hand_grip_closed = False
        s = self.res_scale
        start_hx = self.screen_w + int(90 * s)
        start_hy = -int(60 * s)

        def _reach_frame(_st, p):
            e = 1.0 - (1.0 - p) ** 2
            kx, ky = self._bin_knob_world_pos()
            self.hand_x = start_hx + (kx - start_hx) * e
            self.hand_y = start_hy + (ky - start_hy) * e

        def _open_lid():
            self.hand_grip_closed = True
            self.sound.play_tick()

            def _lid_frame(_st2, p2):
                e2 = 1.0 - (1.0 - p2) ** 2
                self.lid_angle = -115.0 * e2
                kx, ky = self._bin_knob_world_pos()
                self.hand_x, self.hand_y = kx, ky

            self._animate_frames(8, 16, _lid_frame, self._step_lift_and_invert)

        self._animate_frames(7, 16, _reach_frame, _open_lid)

    def _step_lift_and_invert(self):
        s = self.res_scale
        start_cx = self.bin_home_x + self.bin_w / 2.0
        start_cy = self.bin_home_y + self.bin_h / 2.0
        # Hedef: Soldaki çöplüğün tam üstünde ters dönmüş konum
        target_cx = self.dump_x + self.dump_w * 0.56
        target_cy = self.dump_target_y - int(125 * s)

        # Elin önce kova kenarına geçmesi + kaldırıp ters çevirmesi
        def _frame(_st, p):
            e = 1.0 - (1.0 - p) ** 2
            self.bin_cx = start_cx + (target_cx - start_cx) * e
            arc_lift = math.sin(math.pi * p) * int(60 * s)
            self.bin_cy = start_cy + (target_cy - start_cy) * e - arc_lift
            self.bin_angle = -152.0 * e
            hx, hy = self._bin_rim_handle_pos()
            self.hand_x, self.hand_y = hx, hy

        self._animate_frames(14, 16, _frame, self._step_pour_into_dumpster)

    def _step_pour_into_dumpster(self):
        if hasattr(self.sound, "play_trash_swish"):
            self.sound.play_trash_swish()
        else:
            self.sound.play_reveal()

        s = self.res_scale
        base_cx = self.bin_cx
        base_cy = self.bin_cy
        dump_mouth_y = self.dump_target_y + int(32 * s)
        colors = ["#34d399", "#38bdf8", "#facc15", "#ffffff"]

        total_frames = 26
        frame_idx = 0

        def _tick():
            nonlocal frame_idx
            if self._is_closing:
                return
            frame_idx += 1

            # Kovayı hafifçe sallayarak içindekileri tamamen dök
            if frame_idx <= 16:
                self.bin_cy = base_cy + math.sin(frame_idx * 1.4) * int(9 * s)
                self.bin_angle = -152.0 + math.sin(frame_idx * 1.1) * 7.0
            else:
                self.bin_cy = base_cy
                self.bin_angle = -152.0
            self.hand_x, self.hand_y = self._bin_rim_handle_pos()

            # Ağız koordinatını hesapla ve kağıtları sırayla dök
            mouth_x, mouth_y = _rot_pt(self.bin_cx, self.bin_cy - self.bin_h * 0.35, self.bin_cx, self.bin_cy, self.bin_angle)

            for b in self.balls:
                if not b["spawned"] and frame_idx >= b["delay"]:
                    b["spawned"] = True
                    b["x"] = mouth_x + random.uniform(-20 * s, 20 * s)
                    b["y"] = mouth_y + random.uniform(-6 * s, 6 * s)
                if not b["spawned"] or b["settled"]:
                    continue

                b["x"] += b["vx"]
                b["y"] += b["vy"]
                b["vy"] += 1.35 * s
                b["rot"] += b["vrot"]

                if b["y"] >= dump_mouth_y:
                    b["settled"] = True
                    self.dump_fill_level = min(1.0, self.dump_fill_level + 0.08)
                    self.dump_bounce = min(8.0 * s, self.dump_bounce + 2.5 * s)
                    for _ in range(2):
                        ang = random.uniform(-math.pi * 0.9, -math.pi * 0.1)
                        spd = random.uniform(2.0, 5.0) * s
                        self.sparkles.append({
                            "x": b["x"],
                            "y": dump_mouth_y - int(4 * s),
                            "vx": math.cos(ang) * spd,
                            "vy": math.sin(ang) * spd,
                            "char": random.choice(["✦", "•"]),
                            "color": random.choice(colors),
                            "size": random.randint(9, 13),
                            "life": 1.0,
                        })

            self.dump_bounce *= 0.80
            for sp in self.sparkles:
                if sp["life"] > 0:
                    sp["x"] += sp["vx"]
                    sp["y"] += sp["vy"]
                    sp["life"] -= 0.14

            self._draw_scene()
            if frame_idx < total_frames:
                self.after(16, _tick)
            else:
                self.dump_bounce = 0.0
                self.done_badge_visible = True
                self._step_return_to_spot()

        _tick()

    def _step_return_to_spot(self):
        s = self.res_scale
        start_cx = self.bin_cx
        start_cy = self.bin_cy
        start_ang = self.bin_angle
        home_cx = self.bin_home_x + self.bin_w / 2.0
        home_cy = self.bin_home_y + self.bin_h / 2.0

        def _move_frame(_st, p):
            e = 1.0 - (1.0 - p) ** 2
            self.bin_cx = start_cx + (home_cx - start_cx) * e
            arc = math.sin(math.pi * p) * int(50 * s)
            self.bin_cy = start_cy + (home_cy - start_cy) * e - arc
            self.bin_angle = start_ang * (1.0 - e)
            self.hand_x, self.hand_y = self._bin_rim_handle_pos()

        def _close_lid():
            self.sound.play_tick()

            def _lid_frame(_st2, p2):
                e2 = 1.0 - (1.0 - p2) ** 2
                self.lid_angle = -115.0 * (1.0 - e2)
                self.hand_x, self.hand_y = self._bin_knob_world_pos()

            self._animate_frames(7, 16, _lid_frame, self._step_exit_down)

        self._animate_frames(13, 16, _move_frame, _close_lid)

    def _step_exit_down(self):
        self.hand_grip_closed = False
        s = self.res_scale
        start_hx, start_hy = self.hand_x, self.hand_y
        end_hx, end_hy = float(self.screen_w + int(140 * s)), float(-int(100 * s))
        start_bin_cy = self.bin_cy
        end_bin_cy = float(self.screen_h + self.bin_h + int(60 * s))
        start_dump_y = self.dump_y
        end_dump_y = float(self.screen_h + self.dump_h + int(60 * s))

        def _exit_frame(_st, p):
            e = p ** 2
            self.hand_x = start_hx + (end_hx - start_hx) * e
            self.hand_y = start_hy + (end_hy - start_hy) * e
            self.bin_cy = start_bin_cy + (end_bin_cy - start_bin_cy) * e
            self.dump_y = start_dump_y + (end_dump_y - start_dump_y) * e

        self._animate_frames(9, 16, _exit_frame, self.skip_and_close)

    def skip_and_close(self):
        if self._is_closing:
            return
        self._is_closing = True
        try:
            self.destroy()
        except Exception:
            pass
        _cleanup_tmp_bg(self._linux_bg_tmp)
        self._linux_bg_tmp = None
        if self.on_finish:
            try:
                self.on_finish()
            except Exception:
                pass
