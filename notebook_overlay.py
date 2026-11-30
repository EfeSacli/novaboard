import sys
import math
import random
from datetime import datetime
import tkinter as tk
import customtkinter as ctk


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
        self.geometry(f"{screen_w}x{screen_h}+0+0")

        self.transparent_key = "#000001"
        if sys.platform == "win32":
            try:
                self.attributes("-transparentcolor", self.transparent_key)
            except Exception:
                pass
        else:
            self.transparent_key = "#0f172a"
            try:
                self.attributes("-alpha", 0.92)
            except Exception:
                pass
        self.configure(fg_color=self.transparent_key)

        self.canvas = tk.Canvas(self, width=screen_w, height=screen_h, bg=self.transparent_key, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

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
        return ("Segoe UI", -px, "bold") if bold else ("Segoe UI", -px)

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
        self.canvas.delete("all")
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

        if self.phase in ("impact", "bin_out") and self.splash_particles:
            self._draw_particle_list(self.splash_particles)

        # Sağ üst köşe atlama butonu
        btn_w, btn_h = int(190 * s), int(34 * s)
        bx1, by1 = sw - btn_w - int(20 * s), int(16 * s)
        self.canvas.create_rectangle(bx1, by1, bx1 + btn_w, by1 + btn_h, fill="#1e293b", outline="#475569", width=1.5)
        self.canvas.create_text(bx1 + btn_w // 2, by1 + btn_h // 2, text="✕ Geç / Kapat (ESC)", font=self._cfont(10), fill="#f8fafc")

    def _draw_notebook_paper(self, px, py, pw, ph):
        px, py, pw, ph = int(px), int(py), int(pw), int(ph)
        s = self.res_scale
        is_dark_paper = self.paper_style == "Koyu Kara Tahta"
        paper_bg = "#0f172a" if is_dark_paper else "#fdfcf7"
        paper_border = "#334155" if is_dark_paper else "#cbd5e1"
        line_col = "#1e293b" if is_dark_paper else "#e2e8f0"
        name_col = "#f8fafc" if is_dark_paper else "#0f172a"
        shadow_col = "#334155" if is_dark_paper else "#94a3b8"

        for off_x, off_y, col in [(16, 16, "#0f172a"), (12, 12, "#1e293b"), (8, 8, "#334155"), (4, 4, "#475569")]:
            ox, oy = int(off_x * s), int(off_y * s)
            self.canvas.create_rectangle(px + ox, py + oy, px + pw + ox, py + ph + oy, fill=col, outline="")

        self.canvas.create_rectangle(px, py, px + pw, py + ph, fill=paper_bg, outline=paper_border, width=2)

        for hy in (py + int(80 * s), py + ph // 2, py + ph - int(80 * s)):
            self.canvas.create_oval(
                px + int(20 * s), hy - int(12 * s), px + int(48 * s), hy + int(12 * s),
                fill=self.transparent_key, outline="#94a3b8", width=2
            )
            self.canvas.create_line(px + int(10 * s), hy, px + int(28 * s), hy, fill="#64748b", width=3)

        self.canvas.create_line(px + int(58 * s), py + int(8 * s), px + int(58 * s), py + ph - int(8 * s), fill="#94a3b8", dash=(4, 5), width=1.5)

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
            px + pw - int(24 * s), py + int(22 * s), text=f"{self.class_name.upper()} • {today_str}",
            font=self._cfont(10), fill="#94a3b8" if is_dark_paper else "#64748b", anchor="e",
        )
        self.canvas.create_text(
            margin_x + int(16 * s), py + int(22 * s), text=f"{self.school_title.upper()}",
            font=self._cfont(9), fill="#94a3b8", anchor="w",
        )

        name_center_x = (margin_x + px + pw) // 2
        name_center_y = py + (ph // 2) - int(15 * s)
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

        badge_y = name_center_y + int((font_size // 2 + 34) * s)
        bw_half = max(int(175 * s), int(len(self.badge_text) * 5.2 * s))
        bh_half = int(16 * s)
        self.canvas.create_rectangle(
            name_center_x - bw_half, badge_y - bh_half, name_center_x + bw_half, badge_y + bh_half,
            fill="#0369a1", outline="#38bdf8", width=2,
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

        jx = math.sin(f * 18) * 8 * (1.0 - f)
        jy = math.cos(f * 18) * 6 * (1.0 - f)

        p1 = (cx - cur_w / 2 + 20 * f * math.sin(f * 6) + jx, cy - cur_h / 2 + 15 * f + jy)
        p2 = (cx + cur_w / 2 - 25 * f + jx, cy - cur_h / 2 + 20 * f * math.cos(f * 5) + jy)
        p3 = (cx + cur_w / 2 - 10 * f + jx, cy + cur_h / 2 - 20 * f + jy)
        p4 = (cx - cur_w / 2 + 30 * f * math.cos(f * 7) + jx, cy + cur_h / 2 - 15 * f + jy)

        facets = [
            (p1, p2, "#f8fafc", "#cbd5e1"),
            (p2, p3, "#e2e8f0", "#94a3b8"),
            (p3, p4, "#cbd5e1", "#94a3b8"),
            (p4, p1, "#f1f5f9", "#cbd5e1"),
        ]
        for a, b, fill_c, out_c in facets:
            self.canvas.create_polygon(a[0], a[1], b[0], b[1], cx, cy, fill=fill_c, outline=out_c, width=1.5)

        if f > 0.15:
            for pt, col in [(p1, "#64748b"), (p2, "#64748b"), (p3, "#94a3b8"), (p4, "#94a3b8")]:
                self.canvas.create_line(pt[0], pt[1], cx, cy, fill=col, width=2)
            self.canvas.create_line(cx - 25 * f, cy - 12, cx + 25 * f, cy + 18, fill="#ef4444", width=2)

    def _draw_paper_ball(self, x, y, rot):
        r = 34
        if self.phase == "toss" and self.trail_positions:
            for idx, (tx, ty, _trot) in enumerate(self.trail_positions):
                alpha_r = int(r * (0.55 + 0.15 * idx))
                self.canvas.create_oval(tx - alpha_r, ty - alpha_r, tx + alpha_r, ty + alpha_r, fill="#334155", outline="")

        points = []
        for i in range(12):
            ang = math.radians(rot + i * 30)
            rad = r + (7 if i % 2 == 0 else -6) + (3 if i % 3 == 0 else 0)
            points.extend([x + rad * math.cos(ang), y + rad * math.sin(ang)])

        self.canvas.create_oval(x - r + 6, y - r + 8, x + r + 6, y + r + 8, fill="#020617", outline="")
        self.canvas.create_polygon(points, fill="#fdfbf7", outline="#94a3b8", width=2)

        for k in range(5):
            ang1 = math.radians(rot + k * 72)
            ang2 = math.radians(rot + k * 72 + 36)
            self.canvas.create_line(x, y, x + (r - 6) * math.cos(ang1), y + (r - 6) * math.sin(ang1), fill="#cbd5e1", width=2)
            self.canvas.create_line(
                x + 6 * math.cos(ang2), y + 6 * math.sin(ang2),
                x + (r - 10) * math.cos(ang2), y + (r - 10) * math.sin(ang2),
                fill="#38bdf8" if k % 2 == 0 else "#f87171", width=1.5,
            )

    @staticmethod
    def _rot_pt(x: float, y: float, px: float, py: float, angle_deg: float):
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        dx, dy = x - px, y - py
        return px + dx * ca - dy * sa, py + dx * sa + dy * ca

    @classmethod
    def _rot_pts(cls, pts, px: float, py: float, angle_deg: float):
        flat = []
        for x, y in pts:
            rx, ry = cls._rot_pt(x, y, px, py, angle_deg)
            flat.extend([rx, ry])
        return flat

    def _draw_trash_bin(self, bx, by, bw, bh):
        s = self.res_scale
        cx = bx + bw / 2.0
        cy = by + bh / 2.0
        ang = self.bin_angle

        # Zemin gölgesi
        self.canvas.create_oval(
            self.bin_target_x - int(10 * s), self.bin_target_y + bh - int(12 * s),
            self.bin_target_x + bw + int(10 * s), self.bin_target_y + bh + int(12 * s),
            fill="#020617", outline="",
        )

        hw = bw / 2.0
        hh = bh / 2.0
        top_y = cy - hh + int(22 * s)
        bot_y = cy + hh
        inset = int(20 * s)

        # Kova ağzı koyu iç boşluğu
        mouth_local = [
            (cx - hw + int(6 * s), top_y - int(8 * s)),
            (cx + hw - int(6 * s), top_y - int(8 * s)),
            (cx + hw - int(4 * s), top_y + int(12 * s)),
            (cx - hw + int(4 * s), top_y + int(12 * s)),
        ]
        self.canvas.create_polygon(self._rot_pts(mouth_local, cx, cy, ang), fill="#020617", outline="#38bdf8", width=2)

        # Gövde
        body_local = [
            (cx - hw, top_y),
            (cx + hw, top_y),
            (cx + hw - inset, bot_y),
            (cx - hw + inset, bot_y),
        ]
        self.canvas.create_polygon(
            self._rot_pts(body_local, cx, cy, ang),
            fill="#0f172a", outline="#38bdf8", width=2.5,
        )

        # Yatay gövde çizgileri
        for ratio in (0.25, 0.5, 0.75):
            ly = top_y + (bot_y - top_y) * ratio
            lx1 = cx - hw + inset * ratio
            lx2 = cx + hw - inset * ratio
            p1 = self._rot_pt(lx1, ly, cx, cy, ang)
            p2 = self._rot_pt(lx2, ly, cx, cy, ang)
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#334155", width=2)

        # Üst ağız çerçevesi
        rim_local = [
            (cx - hw - int(4 * s), top_y - int(5 * s)),
            (cx + hw + int(4 * s), top_y - int(5 * s)),
            (cx + hw + int(2 * s), top_y + int(7 * s)),
            (cx - hw - int(2 * s), top_y + int(7 * s)),
        ]
        self.canvas.create_polygon(self._rot_pts(rim_local, cx, cy, ang), fill="#1e293b", outline="#38bdf8", width=2)

        # Geri dönüşüm simgesi ve NOVABOARD yazısı
        tcx, tcy = self._rot_pt(cx, cy + int(8 * s), cx, cy, ang)
        self.canvas.create_text(tcx, tcy, text="♻", font=self._cfont(28, bold=False), fill="#38bdf8", angle=-ang)
        bcx, bcy = self._rot_pt(cx, cy + int(42 * s), cx, cy, ang)
        self.canvas.create_text(bcx, bcy, text="NOVABOARD", font=self._cfont(7), fill="#94a3b8", angle=-ang)

        # Menteşeli kapak ve sap (kağıt atılırken açılır, girdikten sonra kapanır)
        hinge_lx = cx + hw + int(4 * s)
        hinge_ly = top_y - int(6 * s)
        lid_h = int(14 * s)
        lid_local = [
            (cx - hw - int(7 * s), hinge_ly - lid_h),
            (hinge_lx + int(3 * s), hinge_ly - lid_h),
            (hinge_lx + int(3 * s), hinge_ly + int(3 * s)),
            (cx - hw - int(7 * s), hinge_ly + int(3 * s)),
        ]
        knob_local = [
            (cx - int(22 * s), hinge_ly - lid_h - int(10 * s)),
            (cx + int(22 * s), hinge_ly - lid_h - int(10 * s)),
            (cx + int(18 * s), hinge_ly - lid_h),
            (cx - int(18 * s), hinge_ly - lid_h),
        ]
        lid_opened = [self._rot_pt(px, py, hinge_lx, hinge_ly, -self.lid_angle) for px, py in lid_local]
        knob_opened = [self._rot_pt(px, py, hinge_lx, hinge_ly, -self.lid_angle) for px, py in knob_local]
        self.canvas.create_polygon(self._rot_pts(knob_opened, cx, cy, ang), fill="#38bdf8", outline="#0f172a", width=2)
        self.canvas.create_polygon(self._rot_pts(lid_opened, cx, cy, ang), fill="#1e293b", outline="#38bdf8", width=2.5)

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

        self._run_frames(max(4, int(8 * self.speed_mul)), 14, _frame, _done)

    def _step_bin_slide_up(self):
        if self._is_closing:
            return
        self.phase = "bin_in"
        start_y = self.screen_h + 80

        def _frame(_step, progress):
            eased = 1.0 - math.pow(1.0 - progress, 2)
            self.bin_current_y = start_y - eased * (start_y - self.bin_target_y)

        def _done():
            self.bin_current_y = self.bin_target_y
            self.after(40, self._step_crumple_paper)

        self._run_frames(7, 14, _frame, _done)

    def _step_crumple_paper(self):
        if self._is_closing:
            return
        self.phase = "crumple"
        self.sound.play_crumple()

        def _frame(_step, progress):
            self.crumple_factor = progress
            # Kağıt buruşturulup fırlatılmaya hazırlanırken kapak açılır
            eased = 1.0 - (1.0 - progress) ** 2
            self.lid_angle = -115.0 * eased

        def _done():
            self.crumple_factor = 1.0
            self.lid_angle = -115.0
            self.after(30, self._step_toss_ball)

        self._run_frames(8, 14, _frame, _done)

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
            if len(self.trail_positions) > 3:
                self.trail_positions.pop(0)
            self.ball_x = start_x + (target_x - start_x) * t
            self.ball_y = start_y + (target_y - start_y) * t - 230 * math.sin(math.pi * t)
            self.ball_rot = int(t * 720)

        def _done():
            self.sound.play_trash_swish()
            self._step_basket_impact()

        self._run_frames(10, 14, _frame, _done)

    def _step_basket_impact(self):
        if self._is_closing:
            return
        self.phase = "impact"
        self.ball_y = self.screen_h + 200
        self._init_splash_particles()

        total_frames = 14
        idx = 0
        s = self.res_scale

        def _bounce():
            nonlocal idx
            if self._is_closing:
                return
            idx += 1
            p = idx / float(total_frames)

            for sp in self.splash_particles:
                sp["x"] += sp["vx"] * 1.6
                sp["y"] += sp["vy"] * 1.6
                sp["vy"] += 0.65
                sp["life"] -= 0.16

            # İlk 6 karede kapak hızla kapanır, ardından kova sağa-sola sallanıp yerine oturur
            if p <= 0.45:
                lid_t = p / 0.45
                self.lid_angle = -115.0 * (1.0 - lid_t ** 2)
            else:
                self.lid_angle = 0.0

            decay = max(0.0, 1.0 - p)
            self.bin_bounce = int(math.sin(idx * 1.6) * 12 * s * decay)
            self.bin_shake_x = math.sin(idx * 2.1) * 9.0 * s * decay
            self.bin_angle = math.sin(idx * 1.9) * 10.0 * decay

            self._draw_scene()

            if idx < total_frames:
                self.after(16, _bounce)
            else:
                self.lid_angle = 0.0
                self.bin_bounce = 0
                self.bin_shake_x = 0.0
                self.bin_angle = 0.0
                self.after(90, self._step_bin_slide_down)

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

        self.overrideredirect(True)
        self.attributes("-topmost", True)

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        self.geometry(f"{screen_w}x{screen_h}+0+0")

        self.transparent_key = "#000001"
        if sys.platform == "win32":
            try:
                self.attributes("-transparentcolor", self.transparent_key)
            except Exception:
                pass
        else:
            self.transparent_key = "#0f172a"
            try:
                self.attributes("-alpha", 0.90)
            except Exception:
                pass
        self.configure(fg_color=self.transparent_key)

        self.canvas = tk.Canvas(self, width=screen_w, height=screen_h, bg=self.transparent_key, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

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
        self._init_balls()

        for key in ("<Escape>", "<space>", "<Return>"):
            self.bind(key, lambda _e: self.skip_and_close())
        self.canvas.bind("<Button-1>", lambda _e: self.skip_and_close())

        self._step_enter()

    def _cfont(self, pt_size: int, bold: bool = True):
        px = max(10, int(round(pt_size * 1.33 * self.res_scale * self.font_corr)))
        return ("Segoe UI", -px, "bold") if bold else ("Segoe UI", -px)

    @staticmethod
    def _rot_pts(pts, px: float, py: float, angle_deg: float):
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        flat = []
        for x, y in pts:
            dx, dy = x - px, y - py
            flat.extend([px + dx * ca - dy * sa, py + dx * sa + dy * ca])
        return flat

    @staticmethod
    def _rot_pt(x: float, y: float, px: float, py: float, angle_deg: float):
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        dx, dy = x - px, y - py
        return px + dx * ca - dy * sa, py + dx * sa + dy * ca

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
            dx - int(18 * s), self.dump_target_y + dh - int(14 * s),
            dx + dw + int(18 * s), self.dump_target_y + dh + int(18 * s),
            fill="#020617", outline="",
        )

        # Tekerlekler
        wheel_r = int(16 * s)
        for wx in (dx + int(38 * s), dx + dw - int(38 * s)):
            wy = dy + dh - wheel_r // 2
            self.canvas.create_oval(wx - wheel_r, wy - wheel_r, wx + wheel_r, wy + wheel_r, fill="#1e293b", outline="#64748b", width=3)
            self.canvas.create_oval(wx - wheel_r * 0.4, wy - wheel_r * 0.4, wx + wheel_r * 0.4, wy + wheel_r * 0.4, fill="#94a3b8", outline="")

        # Çöplüğün koyu iç boşluğu (üstten görünen derinlik)
        inset = int(20 * s)
        mouth_h = int(34 * s)
        self.canvas.create_oval(
            dx + int(4 * s), dy + int(10 * s),
            dx + dw - int(4 * s), dy + mouth_h + int(12 * s),
            fill="#090d16", outline="#065f46", width=2,
        )

        # Döküldükçe yükselen kağıt yığını (çöplük içi)
        if self.dump_fill_level > 0.05:
            pile_h = int(min(26 * s, self.dump_fill_level * 26 * s))
            for k in range(int(3 + self.dump_fill_level * 7)):
                px = dx + int(40 * s) + ((k * 37) % int(dw - 80 * s))
                py = dy + int(34 * s) - (k % 3) * int(4 * s) - pile_h // 3
                pr = int(15 * s)
                self.canvas.create_oval(px - pr, py - pr * 0.65, px + pr, py + pr * 0.65, fill="#f1f5f9", outline="#94a3b8", width=1.5)

        # Arkaya açılmış büyük çöplük kapağı
        lid_pts = [
            dx - int(6 * s), dy + int(22 * s),
            dx - int(30 * s), dy - int(42 * s),
            dx + dw * 0.62, dy - int(54 * s),
            dx + dw * 0.72, dy + int(14 * s),
        ]
        self.canvas.create_polygon(lid_pts, fill="#064e3b", outline="#10b981", width=2.5)

        # Ana yeşil/zümrüt çöplük konteyner gövdesi
        body_pts = [
            dx, dy + int(28 * s),
            dx + dw, dy + int(28 * s),
            dx + dw - inset, dy + dh - int(14 * s),
            dx + inset, dy + dh - int(14 * s),
        ]
        self.canvas.create_polygon(body_pts, fill="#065f46", outline="#34d399", width=2.5)

        # Üst kalın konteyner çerçeve dudağı
        self.canvas.create_rectangle(
            dx - int(8 * s), dy + int(20 * s),
            dx + dw + int(8 * s), dy + int(38 * s),
            fill="#047857", outline="#6ee7b7", width=2,
        )

        # Konteyner oluk çizgileri
        for rx_ratio in (0.25, 0.50, 0.75):
            rx = dx + dw * rx_ratio
            self.canvas.create_line(
                rx, dy + int(46 * s), rx, dy + dh - int(26 * s),
                fill="#047857", width=max(2, int(4 * s)),
            )

        # Etiket: GERİ DÖNÜŞÜM / ÇÖPLÜK
        self.canvas.create_text(
            dx + dw // 2, dy + dh * 0.56,
            text="♻ ÇÖPLÜK", font=self._cfont(16, bold=True), fill="#ecfdf5",
        )
        self.canvas.create_text(
            dx + dw // 2, dy + dh * 0.72,
            text="SIRA YENİLENİYOR", font=self._cfont(8, bold=True), fill="#a7f3d0",
        )

    def _draw_small_bin(self):
        s = self.res_scale
        cx, cy = self.bin_cx, self.bin_cy
        bw, bh = self.bin_w, self.bin_h
        ang = self.bin_angle

        # Kova ev konumundayken altında gölge göster
        if abs(ang) < 25 and abs(cx - (self.bin_home_x + bw / 2.0)) < 40 * s:
            self.canvas.create_oval(
                self.bin_home_x - int(10 * s), self.bin_home_y + bh - int(12 * s),
                self.bin_home_x + bw + int(10 * s), self.bin_home_y + bh + int(12 * s),
                fill="#020617", outline="",
            )

        # Kovanın kendi yerel koordinatları (merkezi cx, cy)
        hw = bw / 2.0
        hh = bh / 2.0
        top_y = cy - hh + int(22 * s)
        bot_y = cy + hh
        inset = int(20 * s)

        # Gövde köşeleri
        body_local = [
            (cx - hw, top_y),
            (cx + hw, top_y),
            (cx + hw - inset, bot_y),
            (cx - hw + inset, bot_y),
        ]
        # Kova ağzı koyu iç kısım (kapak açılınca içindeki kağıtlar görünür)
        mouth_local = [
            (cx - hw + int(6 * s), top_y - int(8 * s)),
            (cx + hw - int(6 * s), top_y - int(8 * s)),
            (cx + hw - int(4 * s), top_y + int(12 * s)),
            (cx - hw + int(4 * s), top_y + int(12 * s)),
        ]
        self.canvas.create_polygon(self._rot_pts(mouth_local, cx, cy, ang), fill="#020617", outline="#38bdf8", width=2)

        # Eğer henüz dökülmemişse kova ağzında buruşuk kağıtlar görünür
        if self.lid_angle < -20 and abs(ang) < 110:
            for k in range(3):
                px_l = cx - int(32 * s) + k * int(32 * s)
                py_l = top_y + int(2 * s)
                rx, ry = self._rot_pt(px_l, py_l, cx, cy, ang)
                r_p = int(14 * s)
                self.canvas.create_oval(rx - r_p, ry - r_p * 0.7, rx + r_p, ry + r_p * 0.7, fill="#f8fafc", outline="#94a3b8", width=1.5)

        self.canvas.create_polygon(
            self._rot_pts(body_local, cx, cy, ang),
            fill="#0f172a", outline="#38bdf8", width=2.5,
        )

        # Yatay gövde çizgileri
        for ratio in (0.25, 0.5, 0.75):
            ly = top_y + (bot_y - top_y) * ratio
            lx1 = cx - hw + inset * ratio
            lx2 = cx + hw - inset * ratio
            p1 = self._rot_pt(lx1, ly, cx, cy, ang)
            p2 = self._rot_pt(lx2, ly, cx, cy, ang)
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#334155", width=2)

        # Üst ağız çerçevesi
        rim_local = [
            (cx - hw - int(4 * s), top_y - int(5 * s)),
            (cx + hw + int(4 * s), top_y - int(5 * s)),
            (cx + hw + int(2 * s), top_y + int(7 * s)),
            (cx - hw - int(2 * s), top_y + int(7 * s)),
        ]
        self.canvas.create_polygon(self._rot_pts(rim_local, cx, cy, ang), fill="#1e293b", outline="#38bdf8", width=2)

        # Logo yazısı
        tcx, tcy = self._rot_pt(cx, cy + int(10 * s), cx, cy, ang)
        self.canvas.create_text(tcx, tcy, text="♻", font=self._cfont(28, bold=False), fill="#38bdf8", angle=-ang)

        # Kapak (Sağ menteşe noktasından `lid_angle` kadar açılır)
        hinge_lx = cx + hw + int(4 * s)
        hinge_ly = top_y - int(6 * s)
        lid_h = int(14 * s)
        lid_local = [
            (cx - hw - int(7 * s), hinge_ly - lid_h),
            (hinge_lx + int(3 * s), hinge_ly - lid_h),
            (hinge_lx + int(3 * s), hinge_ly + int(3 * s)),
            (cx - hw - int(7 * s), hinge_ly + int(3 * s)),
        ]
        # Kapak sapı
        knob_local = [
            (cx - int(22 * s), hinge_ly - lid_h - int(10 * s)),
            (cx + int(22 * s), hinge_ly - lid_h - int(10 * s)),
            (cx + int(18 * s), hinge_ly - lid_h),
            (cx - int(18 * s), hinge_ly - lid_h),
        ]
        # Önce menteşe etrafında kapak açılmasını, sonra kovanın genel dönüşünü uygula
        lid_opened = [self._rot_pt(px, py, hinge_lx, hinge_ly, -self.lid_angle) for px, py in lid_local]
        knob_opened = [self._rot_pt(px, py, hinge_lx, hinge_ly, -self.lid_angle) for px, py in knob_local]
        self.canvas.create_polygon(self._rot_pts(knob_opened, cx, cy, ang), fill="#38bdf8", outline="#0f172a", width=2)
        self.canvas.create_polygon(self._rot_pts(lid_opened, cx, cy, ang), fill="#1e293b", outline="#38bdf8", width=2.5)

    def _draw_hand(self):
        if not self.hand_visible:
            return
        s = self.res_scale
        hx, hy = self.hand_x, self.hand_y

        # Kol ve ceket/gömlek manşeti (sağ-üstten uzanır)
        arm_end_x = hx + int(260 * s)
        arm_end_y = hy - int(230 * s)
        self.canvas.create_line(
            hx + int(28 * s), hy - int(18 * s), arm_end_x, arm_end_y,
            fill="#059669", width=int(46 * s), capstyle="round",
        )
        # Beyaz gömlek manşeti
        self.canvas.create_line(
            hx + int(18 * s), hy - int(12 * s), hx + int(44 * s), hy - int(36 * s),
            fill="#f8fafc", width=int(42 * s), capstyle="round",
        )

        # Avuç içi
        palm_r = int(26 * s)
        self.canvas.create_oval(
            hx - palm_r, hy - palm_r * 0.85,
            hx + palm_r, hy + palm_r * 0.85,
            fill="#f5cba7", outline="#a06d46", width=2.5,
        )

        # Parmaklar (kavramış veya tutan görünüm)
        if self.hand_grip_closed:
            for f_off in (-14, -4, 6, 16):
                fx = hx + int(f_off * s)
                fy = hy + int(12 * s)
                self.canvas.create_oval(
                    fx - int(6 * s), fy - int(10 * s), fx + int(6 * s), fy + int(12 * s),
                    fill="#eab88f", outline="#a06d46", width=2,
                )
            # Başparmak
            self.canvas.create_oval(
                hx - int(26 * s), hy - int(4 * s), hx - int(8 * s), hy + int(14 * s),
                fill="#f5cba7", outline="#a06d46", width=2,
            )
        else:
            for f_off in (-14, -4, 6, 16):
                fx = hx + int(f_off * s)
                fy = hy + int(16 * s)
                self.canvas.create_oval(
                    fx - int(5.5 * s), fy - int(12 * s), fx + int(5.5 * s), fy + int(14 * s),
                    fill="#f5cba7", outline="#a06d46", width=2,
                )

    def _draw_paper_ball(self, b):
        if not b["spawned"] or b["settled"]:
            return
        s = self.res_scale * b["scale"]
        r = max(5, int(19 * s))
        x, y, rot = b["x"], b["y"], b["rot"]

        points = []
        for i in range(10):
            ang = math.radians(rot + i * 36)
            rad = r + (int(4 * s) if i % 2 == 0 else -int(3 * s))
            points.extend([x + rad * math.cos(ang), y + rad * math.sin(ang)])

        self.canvas.create_polygon(points, fill="#fdfbf7", outline="#94a3b8", width=1.5)
        self.canvas.create_line(x - r * 0.45, y - r * 0.2, x + r * 0.45, y + r * 0.25, fill="#ef4444", width=1.5)
        if b["label"]:
            self.canvas.create_text(x, y - r - int(9 * s), text=b["label"], font=self._cfont(8), fill="#38bdf8")

    def _draw_scene(self):
        self.canvas.delete("all")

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
        ox, oy = self._rot_pt(knob_lx, knob_ly, hinge_lx, hinge_ly, -self.lid_angle)
        return self._rot_pt(ox, oy, cx, cy, self.bin_angle)

    def _bin_rim_handle_pos(self):
        s = self.res_scale
        cx, cy = self.bin_cx, self.bin_cy
        rx = cx + self.bin_w * 0.36
        ry = cy - self.bin_h * 0.32
        return self._rot_pt(rx, ry, cx, cy, self.bin_angle)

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
            mouth_x, mouth_y = self._rot_pt(self.bin_cx, self.bin_cy - self.bin_h * 0.35, self.bin_cx, self.bin_cy, self.bin_angle)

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
        if self.on_finish:
            try:
                self.on_finish()
            except Exception:
                pass
