import json, os, random, tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk  # pip install pillow

APP_TITLE = "Learn Real Japanese!"
JSON_PATH = "cards.json"
IMG_MAX_W, IMG_MAX_H = 520, 320


class ShowaCards(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("640x560")
        self.resizable(False, False)

        # ヘッダ（カウンタのみ）
        top = ttk.Frame(self)
        top.pack(fill="x", padx=8, pady=6)
        self.idx_label = ttk.Label(top, text="0 / 0", font=("Yu Gothic UI", 11))
        self.idx_label.pack(side="right")

        # カード表示
        self.card_frame = ttk.Frame(self, padding=10)
        self.card_frame.pack(fill="both", expand=True)

        self.title_label = ttk.Label(self.card_frame, font=("Yu Gothic UI", 18, "bold"))
        self.title_label.pack(pady=(6, 2))

        self.img_label = ttk.Label(self.card_frame)
        self.img_label.pack(pady=4)

        # 画像の直下に操作ボタン（前・裏返す・次）
        controls = ttk.Frame(self.card_frame)
        controls.pack(pady=(6, 0))

        # アイコンはあれば使う／無ければNone（＝文字ボタンにフォールバック）
        def _safe_icon(path, size=(24, 24)):
            try:
                im = Image.open(path).resize(size)
                return ImageTk.PhotoImage(im)
            except Exception:
                return None

        self._icon_flip = _safe_icon("assets/flip.png")
        self._icon_next = _safe_icon("assets/next.png")



        # 裏返す
        if self._icon_flip:
            ttk.Button(controls, image=self._icon_flip, command=self.flip_card).pack(side="left", padx=8)
        else:
            ttk.Button(controls, text=" 裏返す", padding=(12, 6), command=self.flip_card).pack(side="left", padx=8)

        # 次へ
        if self._icon_next:
            ttk.Button(controls, image=self._icon_next, command=self.next_card).pack(side="left")
        else:
            ttk.Button(controls, text=" 次へ", padding=(12, 6), command=self.next_card).pack(side="left")

        self.caption_label = ttk.Label(self.card_frame, font=("Yu Mincho", 30))
        self.caption_label.pack(pady=(8, 4))

        # フッタ（メモ用）
        bottom = ttk.Frame(self)
        bottom.pack(fill="x", padx=8, pady=6)
        ttk.Label(bottom, text="備考：").pack(side="left")
        self.note_var = tk.StringVar()
        self.note_entry = ttk.Entry(bottom, textvariable=self.note_var, width=60)
        self.note_entry.pack(side="left", padx=6)

        # データ
        try:
            self.cards = self.load_cards(JSON_PATH)
        except FileNotFoundError:
            messagebox.showerror("エラー", f"{JSON_PATH} が見つかりません。")
            self.destroy()
            return

        if not self.cards:
            messagebox.showerror("エラー", "cards.json が空です。")
            self.destroy()
            return

        self.pos = 0
        self.is_back = False
        self.image_cache = None

        # キー
        self.bind("<space>", lambda e: self.flip_card())
        self.bind("<Right>", lambda e: self.next_card())
        self.bind("<Left>", lambda e: self.prev_card())

        self.render()

    def load_cards(self, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        # 正規化：画像が無くても動くように
        for c in data:
            c.setdefault("front_text", "")
            c.setdefault("back_text", "")
            c.setdefault("front_img", "")
            c.setdefault("back_img", "")
            c.setdefault("note", "")
        return data

    def set_image(self, img_path):
        # 画像がなければプレースホルダ
        if not img_path or not os.path.exists(img_path):
            ph = Image.new("RGB", (IMG_MAX_W, IMG_MAX_H), (245, 245, 245))
            self.image_cache = ImageTk.PhotoImage(ph)
            self.img_label.config(image=self.image_cache)
            return
        im = Image.open(img_path)
        im.thumbnail((IMG_MAX_W, IMG_MAX_H))
        self.image_cache = ImageTk.PhotoImage(im)
        self.img_label.config(image=self.image_cache)

    def render(self):
        n = len(self.cards)
        self.idx_label.config(text=f"{self.pos+1} / {n}（{'裏' if self.is_back else '表'}）")
        card = self.cards[self.pos]
        if self.is_back:
            self.title_label.config(text="Real Japanese")
            self.caption_label.config(text=card["back_text"])
            self.set_image(card.get("back_img", ""))
        else:
            self.title_label.config(text="Now")
            self.caption_label.config(text=card["front_text"])
            self.set_image(card.get("front_img", ""))
        self.note_var.set(card.get("note", ""))

    def flip_card(self):
        self.is_back = not self.is_back
        self.render()

    def next_card(self):
        self.save_note()
        self.pos = (self.pos + 1) % len(self.cards)
        self.is_back = False
        self.render()

    def prev_card(self):
        self.save_note()
        self.pos = (self.pos - 1) % len(self.cards)
        self.is_back = False
        self.render()

    def shuffle_cards(self):
        self.save_note()
        random.shuffle(self.cards)
        self.pos = 0
        self.is_back = False
        self.render()

    def save_note(self):
        # メモはメモリだけ（超シンプル）。必要ならJSONに戻し保存も可
        self.cards[self.pos]["note"] = self.note_var.get()


if __name__ == "__main__":
    ShowaCards().mainloop()
