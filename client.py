import base64
import threading
import os
import random
from socket import socket, AF_INET, SOCK_STREAM
from customtkinter import *
from tkinter import filedialog
from PIL import Image
from datetime import datetime

set_appearance_mode("Dark")

class LoadingWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("600x500")
        self.title("Завантаження...")
        self.resizable(False, False)

        CTkLabel(
            self,
            text="Chat Client",
            font=("Arial", 22, "bold")
        ).pack(pady=(30, 10))

        self.status = CTkLabel(self, text="Ініціалізація")
        self.status.pack(pady=5)

        self.progress = CTkProgressBar(self, width=300)
        self.progress.pack(pady=20)
        self.progress.set(0)

        self.after(300, self.start_loading)

    def start_loading(self):
        steps = [
            "Завантаження інтерфейсу",
            "Підключення до сервера",
            "Застосування теми",
            "Готово!"
        ]

        def load():
            for i, text in enumerate(steps):
                self.status.configure(text=text)
                self.progress.set((i + 1) / len(steps))
                self.update()
                self.after(600)

            self.destroy()
            app = MainWindow()
            app.mainloop()

        self.after(100, load)



class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry("520x520")
        self.title("Chat Client")
        self.username = "User"
        self.current_theme = "Темно синя"
        self.messages = []

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- МЕНЮ ---
        self.menu_frame = CTkFrame(self, width=0, corner_radius=0)
        self.menu_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.menu_frame.grid_propagate(False)

        self.is_show_menu = False
        self.speed_animate_menu = -20

        # --- ЧАТ ---
        self.chat_field = CTkScrollableFrame(self, corner_radius=0)
        self.chat_field.grid(row=0, column=1, padx=10, pady=(40, 10), sticky="nsew")

        # --- ВВІД ---
        self.input_frame = CTkFrame(self, fg_color="transparent")
        self.input_frame.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.message_entry = CTkEntry(
            self.input_frame,
            placeholder_text="Введіть повідомлення",
            height=40
        )
        self.message_entry.grid(row=0, column=0, padx=(0, 5), sticky="ew")
        self.message_entry.bind("<Return>", lambda e: self.send_message())

        # --- КНОПКА ФАЙЛУ ---
        self.open_img_button = CTkButton(
            self.input_frame,
            text="Відправити файл",
            width=120,
            height=40,
            fg_color="#4a90e2",
            hover_color="#357ABD",
            command=self.open_image
        )
        self.open_img_button.grid(row=0, column=1, padx=5)

        # --- КНОПКА ВІДПРАВКИ ---
        self.send_button = CTkButton(
            self.input_frame,
            text="Відправити",
            width=80,
            height=40,
            fg_color="#2ecc71",
            hover_color="#27ae60",
            command=self.send_message
        )
        self.send_button.grid(row=0, column=2)

        # кнопка меню
        self.btn = CTkButton(self, text="▶", width=30, command=self.toggle_show_menu)
        self.btn.place(x=5, y=5)

        self.apply_theme("Темно синя")

        threading.Thread(target=self.safe_connect, daemon=True).start()

    # ---------- МЕРЕЖА ----------
    def safe_connect(self):
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(("localhost", 8080))
        except:
            self.sock = None
            self.add_message("Система: офлайн режим")

    # ---------- МЕНЮ ----------
    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_animate_menu = -20
            self.btn.configure(text="▶")
        else:
            self.is_show_menu = True
            self.speed_animate_menu = 20
            self.btn.configure(text="◀")

            CTkLabel(self.menu_frame, text="Налаштування").pack(pady=(40, 10))

            self.entry = CTkEntry(self.menu_frame, placeholder_text="Ваш нік")
            self.entry.pack(padx=10, pady=5)

            CTkButton(
                self.menu_frame, text="Зберегти нік",
                command=self.save_name
            ).pack(pady=5)

            CTkLabel(self.menu_frame, text="Тема").pack(pady=(20, 5))

            self.theme_option = CTkOptionMenu(
                self.menu_frame,
                values=["Чорна", "Світла", "Темно синя", "Зелена", "Фіолетова"],
                command=self.apply_theme
            )
            self.theme_option.set(self.current_theme)
            self.theme_option.pack(padx=10, pady=5)

        self.show_menu()

    def show_menu(self):
        w = self.menu_frame.winfo_width() + self.speed_animate_menu
        if (self.is_show_menu and w <= 200) or (not self.is_show_menu and w >= 0):
            self.menu_frame.configure(width=w)
            self.after(10, self.show_menu)
            if w <= 5:
                for c in self.menu_frame.winfo_children():
                    c.destroy()

    # ---------- ТЕМИ ----------
    def apply_theme(self, theme):
        self.current_theme = theme
        if theme == "Чорна":
            set_appearance_mode("Dark")
            bg, panel, accent = "#0f0f0f", "#1a1a1a", "#2a2a2a"
        elif theme == "Світла":
            set_appearance_mode("Light")
            bg, panel, accent = "#f5f5f5", "#ffffff", "#dddddd"
        elif theme == "Темно синя":
            set_appearance_mode("Dark")
            bg, panel, accent = "#0b1220", "#111a2e", "#1f3b6d"
        elif theme == "Зелена":
            set_appearance_mode("Dark")
            bg, panel, accent = "#0b2e0b", "#163e16", "#2ecc71"
        elif theme == "Фіолетова":
            set_appearance_mode("Dark")
            bg, panel, accent = "#2a0b2a", "#3e113e", "#9b59b6"
        else:
            bg, panel, accent = "#0b1220", "#111a2e", "#1f3b6d"

        self.configure(fg_color=bg)
        self.menu_frame.configure(fg_color=panel)
        self.chat_field.configure(fg_color=panel)
        self.input_frame.configure(fg_color=panel)
        self.send_button.configure(fg_color="#2ecc71")
        self.open_img_button.configure(fg_color="#4a90e2")
        self.btn.configure(fg_color=accent)

    # ---------- ЧАТ ----------
    def add_message(self, message, img=None):
        msg_frame = CTkFrame(self.chat_field)
        msg_frame.pack(pady=4, padx=5, anchor="w", fill="x")
        self.messages.append(msg_frame)
        

        def remove_message(event):
            msg_frame.destroy()
            if msg_frame in self.messages:
                self.messages.remove(msg_frame)

        msg_frame.bind("<Button-3>", remove_message)

        if img:
            CTkLabel(msg_frame, text=message, image=img, compound="top").pack(padx=10, pady=5)
        else:
            CTkLabel(msg_frame, text=message, wraplength=380, justify="left").pack(padx=10, pady=5)

    def send_message(self):
        msg = self.message_entry.get().strip()
        if not msg:
            return

        cmd = msg.lower()

        if cmd == "time":
            now = datetime.now().strftime("%H:%M:%S")
            self.add_message(f"🕒 Поточний час: {now}")

        elif cmd == "date":
            today = datetime.now().strftime("%d.%m.%Y")
            self.add_message(f"📅 Поточна дата: {today}")

        elif cmd == "/roll":
            num = random.randint(1, 6)
            self.add_message(f"🎲 Випало число: {num}")

        elif cmd.startswith("/calc"):
            expr = msg[5:].strip()
            if not expr:
                self.add_message("🧮 Використання: /calc 2+2")
            else:
                try:
                    result = eval(expr, {"__builtins__": {}})
                    self.add_message(f"🧮 Результат: {result}")
                except:
                    self.add_message("❌ Помилка в обчисленні")

        elif cmd == "/clear":
            for m in self.messages:
                m.destroy()
            self.messages.clear()

        else:
            self.add_message(f"Ви: {msg}")
            if self.sock:
                try:
                    self.sock.sendall(f"TEXT@{self.username}@{msg}\n".encode())
                except:
                    pass

        self.message_entry.delete(0, END)

    def open_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.gif")]
        )
        if not path:
            return

        try:
            with open(path, "rb") as f:
                data = base64.b64encode(f.read()).decode()

            if self.sock:
                self.sock.sendall(
                    f"IMAGE@{self.username}@{os.path.basename(path)}@{data}\n".encode()
                )

            img = CTkImage(Image.open(path), size=(200, 200))
            self.add_message("Ви надіслали зображення:", img)

        except Exception as e:
            self.add_message(f"Помилка: {e}")

    def save_name(self):
        if self.entry.get():
            self.username = self.entry.get()
            self.add_message(f"Нік змінено на: {self.username}")

    def recv_message(self):
        pass


if __name__ == "__main__":
    loading = LoadingWindow()
    loading.mainloop()


