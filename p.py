import random
import tkinter as tk
from collections import deque

BG_MAIN = "#1e1e2e"
BG_PANEL = "#313244"
BG_BOARD = "#11111b"
CELL_CLOSED = "#313244"
CELL_HOVER = "#45475a"
CELL_OPEN = "#181825"
TEXT_LIGHT = "#cdd6f4"

COLORS = {
    1: "#60a5fa",
    2: "#4ade80",
    3: "#f87171",
    4: "#c084fc",
    5: "#fbbf24",
    6: "#22d3ee",
    7: "#f472b6",
    8: "#94a3b8",
}


class Minesweeper:
    def __init__(self, root):
        self.root = root
        self.root.title("Dò Mìn")
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(False, False)
        self.rows, self.cols, self.total_mines = 9, 9, 10
        self.timer_id = None

        top = tk.Frame(root, bg=BG_MAIN, pady=12, padx=14)
        top.pack(fill="x")

        self.mine_lbl = tk.Label(
            top, font=("Consolas", 13, "bold"), bg=BG_PANEL, fg="#f38ba8", padx=10, pady=4
        )
        self.mine_lbl.pack(side="left")

        self.face_btn = tk.Button(
            top, text="🙂", font=("Segoe UI Emoji", 14), bg=BG_PANEL, fg=TEXT_LIGHT,
            activebackground=CELL_HOVER, relief="flat", bd=0, padx=8, pady=1,
            cursor="hand2", command=self.open_settings
        )
        self.face_btn.pack(side="left", expand=True)

        self.time_lbl = tk.Label(
            top, font=("Consolas", 13, "bold"), bg=BG_PANEL, fg="#89b4fa", padx=10, pady=4
        )
        self.time_lbl.pack(side="right")

        self.board = tk.Frame(root, bg=BG_BOARD, padx=4, pady=4)
        self.board.pack(padx=14, pady=(0, 14))
        self.new_game()

    def open_settings(self):
        win = tk.Toplevel(self.root)
        win.title("Cài đặt")
        win.configure(bg=BG_MAIN)
        win.resizable(False, False)
        win.grab_set()

        presets = [
            ("Dễ (9×9 · 10 mìn)", 9, 9, 10),
            ("Trung bình (16×16 · 40 mìn)", 16, 16, 40),
            ("Khó (16×30 · 99 mìn)", 16, 30, 99),
        ]
        for text, r, c, m in presets:
            tk.Button(
                win, text=text, width=24, bg=BG_PANEL, fg=TEXT_LIGHT,
                activebackground=CELL_HOVER, activeforeground=TEXT_LIGHT,
                font=("Segoe UI", 10), relief="flat", pady=5, cursor="hand2",
                command=lambda r=r, c=c, m=m: self._apply(win, r, c, m)
            ).pack(padx=16, pady=(8 if r == 9 else 3, 3))

        form = tk.Frame(win, bg=BG_MAIN, pady=8)
        form.pack(padx=16)
        entries = []
        for idx, (lbl, val) in enumerate([("Số hàng:", self.rows), ("Số cột:", self.cols), ("Số mìn:", self.total_mines)]):
            tk.Label(form, text=lbl, bg=BG_MAIN, fg=TEXT_LIGHT, font=("Segoe UI", 10)).grid(
                row=idx, column=0, sticky="w", pady=3
            )
            ent = tk.Entry(
                form, width=8, bg=BG_PANEL, fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                font=("Consolas", 10), relief="flat", justify="center"
            )
            ent.insert(0, str(val))
            ent.grid(row=idx, column=1, padx=(12, 0), pady=3, ipady=3)
            entries.append(ent)

        def submit():
            try:
                r, c, m = (int(e.get()) for e in entries)
            except ValueError:
                r, c, m = self.rows, self.cols, self.total_mines
            self._apply(win, r, c, m)

        tk.Button(
            win, text="Chơi mới", width=24, bg="#89b4fa", fg="#11111b",
            activebackground="#74c7ec", font=("Segoe UI", 10, "bold"),
            relief="flat", pady=6, cursor="hand2", command=submit
        ).pack(padx=16, pady=(4, 14))

    def _apply(self, win, r, c, m):
        win.destroy()
        self.rows = max(5, min(30, r))
        self.cols = max(5, min(30, c))
        self.total_mines = max(1, min(self.rows * self.cols - 9, m))
        self.new_game()

    def new_game(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.first, self.over, self.sec = True, False, 0
        self.flags, self.opened, self.mines = set(), set(), set()
        self.counts = [[0] * self.cols for _ in range(self.rows)]

        self.face_btn.config(text="🙂")
        self.mine_lbl.config(text=f"🚩 {self.total_mines:03d}")
        self.time_lbl.config(text="⏱ 000")

        for w in self.board.winfo_children():
            w.destroy()
        self.btns = []
        for r in range(self.rows):
            row = []
            for c in range(self.cols):
                b = tk.Button(
                    self.board, width=3, height=1, font=("Consolas", 11, "bold"),
                    bg=CELL_CLOSED, fg=TEXT_LIGHT, activebackground=CELL_OPEN,
                    relief="flat", bd=0, highlightthickness=0, cursor="hand2"
                )
                b.grid(row=r, column=c, padx=1, pady=1)
                b.bind("<Button-1>", lambda e, r=r, c=c: self.left_click(r, c))
                b.bind("<Button-3>", lambda e, r=r, c=c: self.right_click(r, c))
                b.bind("<Enter>", lambda e, r=r, c=c: self._hover(r, c, True))
                b.bind("<Leave>", lambda e, r=r, c=c: self._hover(r, c, False))
                row.append(b)
            self.btns.append(row)

    def _hover(self, r, c, enter):
        if not self.over and (r, c) not in self.opened:
            self.btns[r][c].config(bg=CELL_HOVER if enter else CELL_CLOSED)

    def _tick(self):
        if not self.over:
            self.sec = min(self.sec + 1, 999)
            self.time_lbl.config(text=f"⏱ {self.sec:03d}")
            self.timer_id = self.root.after(1000, self._tick)

    def neighbors(self, r, c):
        for nr in range(max(0, r - 1), min(self.rows, r + 2)):
            for nc in range(max(0, c - 1), min(self.cols, c + 2)):
                if (nr, nc) != (r, c):
                    yield nr, nc

    def place_mines(self, sr, sc):
        safe = {(sr, sc), *self.neighbors(sr, sc)}
        pool = [(r, c) for r in range(self.rows) for c in range(self.cols) if (r, c) not in safe]
        self.mines = set(random.sample(pool, self.total_mines))
        for r, c in self.mines:
            for nr, nc in self.neighbors(r, c):
                self.counts[nr][nc] += 1

    def left_click(self, r, c):
        if self.over or (r, c) in self.flags:
            return
        if self.first:
            self.first = False
            self.place_mines(r, c)
            self._tick()
        if (r, c) in self.opened:
            adj = list(self.neighbors(r, c))
            if self.counts[r][c] > 0 and sum(p in self.flags for p in adj) == self.counts[r][c]:
                for nr, nc in adj:
                    if (nr, nc) not in self.flags and (nr, nc) not in self.opened:
                        if (nr, nc) in self.mines:
                            self.end_game(False, nr, nc)
                            return
                        self.reveal(nr, nc)
                if len(self.opened) == self.rows * self.cols - self.total_mines:
                    self.end_game(True)
            return
        if (r, c) in self.mines:
            self.end_game(False, r, c)
            return
        self.reveal(r, c)
        if len(self.opened) == self.rows * self.cols - self.total_mines:
            self.end_game(True)

    def right_click(self, r, c):
        if self.over or (r, c) in self.opened:
            return
        btn = self.btns[r][c]
        if (r, c) in self.flags:
            self.flags.remove((r, c))
            btn.config(text="")
        else:
            self.flags.add((r, c))
            btn.config(text="🚩", fg="#f38ba8")
        self.mine_lbl.config(text=f"🚩 {self.total_mines - len(self.flags):03d}")

    def reveal(self, sr, sc):
        q = deque([(sr, sc)])
        self.opened.add((sr, sc))
        while q:
            r, c = q.popleft()
            val = self.counts[r][c]
            self.btns[r][c].config(
                bg=CELL_OPEN, cursor="arrow",
                text=str(val) if val else "", fg=COLORS.get(val, TEXT_LIGHT)
            )
            if val == 0:
                for nr, nc in self.neighbors(r, c):
                    if (nr, nc) not in self.opened and (nr, nc) not in self.flags:
                        self.opened.add((nr, nc))
                        q.append((nr, nc))

    def end_game(self, won, hr=-1, hc=-1):
        self.over = True
        self.face_btn.config(text="😎" if won else "😵")
        if won:
            self.mine_lbl.config(text="🚩 000")
            for r, c in self.mines:
                self.btns[r][c].config(text="🚩", fg="#4ade80")
        else:
            for r, c in self.mines:
                if (r, c) == (hr, hc):
                    self.btns[r][c].config(text="💥", bg="#dc2626", fg="white")
                elif (r, c) not in self.flags:
                    self.btns[r][c].config(text="💣", bg="#3b1d2a", fg="#fca5a5")
            for r, c in self.flags - self.mines:
                self.btns[r][c].config(text="❌", bg="#422006", fg="#fde047")


if __name__ == "__main__":
    root = tk.Tk()
    Minesweeper(root)
    root.mainloop()