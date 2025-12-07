import tkinter as tk
from tkinter import messagebox
import random
import time


class Minesweeper:
    DIFFICULTIES = {
        'Лёгкий (9x9, 10 мин)': (9, 9, 10),
        'Средний (16x16, 40 мин)': (16, 16, 40),
        'Сложный (16x30, 99 мин)': (16, 30, 99),
    }

    def __init__(self, master):
        self.master = master
        self.master.title('Сапёр — Python + Tkinter')
        self.master.resizable(False, False)

        self.rows, self.cols, self.mines = self.DIFFICULTIES['Лёгкий (9x9, 10 мин)']
        self.first_click = True
        self.game_over = False
        self.flags = 0
        self.revealed_count = 0
        self.start_time = None
        self.timer_job = None

        self.top_frame = tk.Frame(master)
        self.top_frame.pack(padx=6, pady=6)

        self.mine_label = tk.Label(self.top_frame, text=f'Мины: {self.mines}', font=('Arial', 12))
        self.mine_label.grid(row=0, column=0, padx=6)

        self.timer_label = tk.Label(self.top_frame, text='Время: 0', font=('Arial', 12))
        self.timer_label.grid(row=0, column=1, padx=6)

        self.reset_button = tk.Button(self.top_frame, text='↺ Перезапустить', command=self.reset_game)
        self.reset_button.grid(row=0, column=2, padx=6)

        self.difficulty_var = tk.StringVar(value='Лёгкий (9x9, 10 мин)')
        self.difficulty_menu = tk.OptionMenu(self.top_frame, self.difficulty_var, *self.DIFFICULTIES.keys(), command=self.on_change_difficulty)
        self.difficulty_menu.grid(row=0, column=3, padx=6)

        self.board_frame = tk.Frame(master)
        self.board_frame.pack(padx=6, pady=(0,6))

        self.create_board_widgets()
        self.reset_game()

    def create_board_widgets(self):
        self.buttons = []
        for r in range(self.rows):
            row = []
            for c in range(self.cols):
                b = tk.Button(self.board_frame, width=2, height=1, relief=tk.RAISED, font=('Arial', 12, 'bold'))
                b.grid(row=r, column=c)
                b.bind('<Button-1>', lambda e, rr=r, cc=c: self.on_left_click(rr, cc))
                b.bind('<Button-3>', lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                b.bind('<Button-2>', lambda e, rr=r, cc=c: self.on_right_click(rr, cc))
                row.append(b)
            self.buttons.append(row)

    def reset_board_widgets(self):
        for widget in self.board_frame.winfo_children():
            widget.destroy()
        self.create_board_widgets()

    def on_change_difficulty(self, choice):
        self.rows, self.cols, self.mines = self.DIFFICULTIES[choice]
        self.reset_board_widgets()
        self.reset_game()

    def reset_game(self):
        self.first_click = True
        self.game_over = False
        self.flags = 0
        self.revealed_count = 0
        self.start_time = None
        if self.timer_job:
            self.master.after_cancel(self.timer_job)
            self.timer_job = None
        self.timer_label.config(text='Время: 0')

        self.mines_set = set()
        self.numbers = [[0]*self.cols for _ in range(self.rows)]
        self.revealed = [[False]*self.cols for _ in range(self.rows)]
        self.flagged = [[False]*self.cols for _ in range(self.rows)]

        self.mine_label.config(text=f'Мины: {self.mines - self.flags}')
        for r in range(self.rows):
            for c in range(self.cols):
                b = self.buttons[r][c]
                b.config(text='', state=tk.NORMAL, relief=tk.RAISED, bg='SystemButtonFace')

    def place_mines(self, safe_r, safe_c):
        all_cells = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        forbidden = {(safe_r, safe_c)}
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = safe_r + dr, safe_c + dc
                if 0 <= rr < self.rows and 0 <= cc < self.cols:
                    forbidden.add((rr, cc))
        candidates = [cell for cell in all_cells if cell not in forbidden]
        mines_positions = random.sample(candidates, k=self.mines)
        self.mines_set = set(mines_positions)

        for (mr, mc) in self.mines_set:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = mr + dr, mc + dc
                    if 0 <= rr < self.rows and 0 <= cc < self.cols:
                        if (rr, cc) not in self.mines_set:
                            self.numbers[rr][cc] += 1

    def on_left_click(self, r, c):
        if self.game_over or self.flagged[r][c]:
            return
        if self.first_click:
            self.start_time = time.time()
            self.update_timer()
            self.place_mines(r, c)
            self.first_click = False

        if (r, c) in self.mines_set:
            self.reveal_mine(r, c, exploded=True)
            self.game_lost()
        else:
            self.reveal_cell(r, c)
            self.check_win()

    def on_right_click(self, r, c):
        if self.game_over or self.revealed[r][c]:
            return
        if not self.flagged[r][c]:
            self.flagged[r][c] = True
            self.buttons[r][c].config(text='⚑', fg='red')
            self.flags += 1
        else:
            self.flagged[r][c] = False
            self.buttons[r][c].config(text='')
            self.flags -= 1
        self.mine_label.config(text=f'Мины: {max(self.mines - self.flags, 0)}')
        self.check_win()

    def reveal_cell(self, r, c):
        if self.revealed[r][c] or self.flagged[r][c]:
            return
        self.revealed[r][c] = True
        self.revealed_count += 1
        b = self.buttons[r][c]
        b.config(relief=tk.SUNKEN, state=tk.DISABLED)

        num = self.numbers[r][c]
        if num > 0:
            b.config(text=str(num), disabledforeground=self.color_for_number(num))
        else:
            b.config(text='')
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < self.rows and 0 <= cc < self.cols:
                        if not self.revealed[rr][cc]:
                            self.reveal_cell(rr, cc)

    def reveal_mine(self, r, c, exploded=False):
        for (mr, mc) in self.mines_set:
            b = self.buttons[mr][mc]
            if (mr, mc) == (r, c) and exploded:
                b.config(text='💣', bg='orange', disabledforeground='black')
            else:
                b.config(text='💣', disabledforeground='black')
            b.config(state=tk.DISABLED, relief=tk.SUNKEN)

    def game_lost(self):
        self.game_over = True
        if self.timer_job:
            self.master.after_cancel(self.timer_job)
            self.timer_job = None
        messagebox.showinfo('Игра окончена', 'Вы наступили на мину. Вы проиграли!')

    def check_win(self):
        total_cells = self.rows * self.cols
        if self.revealed_count == total_cells - self.mines:
            self.game_won()
            return
        if self.flags == self.mines:
            flagged_mines = sum(1 for (r, c) in self.mines_set if self.flagged[r][c])
            if flagged_mines == self.mines:
                self.game_won()

    def game_won(self):
        self.game_over = True
        if self.timer_job:
            self.master.after_cancel(self.timer_job)
            self.timer_job = None
        for r in range(self.rows):
            for c in range(self.cols):
                self.buttons[r][c].config(state=tk.DISABLED)
        elapsed = int(time.time() - self.start_time) if self.start_time else 0
        messagebox.showinfo('Победа!', f'Поздравляю! Вы выиграли за {elapsed} секунд.')

    def update_timer(self):
        if not self.start_time or self.game_over:
            return
        elapsed = int(time.time() - self.start_time)
        self.timer_label.config(text=f'Время: {elapsed}')
        self.timer_job = self.master.after(1000, self.update_timer)

    @staticmethod
    def color_for_number(n):
        colors = {
            1: '#0000FF',
            2: '#008200',
            3: '#FF0000',
            4: '#000084',
            5: '#840000',
            6: '#008284',
            7: '#000000',
            8: '#808080',
        }
        return colors.get(n, '#000000')


if __name__ == '__main__':
    root = tk.Tk()
    app = Minesweeper(root)
    root.mainloop()
