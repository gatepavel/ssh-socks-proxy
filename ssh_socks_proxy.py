#!/usr/bin/env python3
"""
SSH SOCKS5 Proxy Manager для macOS
Приложение для создания локального SOCKS5 прокси через SSH туннель
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import threading
import signal
import os
import sys
import time
import base64
from datetime import datetime

# Иконка Telegram (28x28 PNG, круглая, прозрачный фон, base64)
TELEGRAM_ICON_B64 = (
    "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"
)


class SSHProxyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SSH SOCKS5 Proxy Manager")
        self.root.geometry("600x700")
        self.root.resizable(True, True)

        # Процесс SSH
        self.ssh_process = None
        self.is_running = False
        self.user_stopped = False
        self.reconnect_in_progress = False
        self.last_cmd = None
        self.last_password = None
        # Пауза перед повторным запуском SSH после обрыва.
        self.reconnect_delay_seconds = 5
        self.reconnect_attempt = 0
        self.max_log_bytes = 1 * 1024 * 1024  # ~1MB limit for log text

        # Таймаут на "потерю связи" для SSH (примерно за это время ssh завершится после пропадания связи).
        # Используем: ServerAliveInterval * ServerAliveCountMax (приближенно).
        self.connection_loss_timeout_seconds = 5

        self.config_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "proxy_config.conf"
        )

        # Загружаем иконку Telegram из base64
        icon_data = base64.b64decode(TELEGRAM_ICON_B64)
        self.telegram_icon = tk.PhotoImage(data=base64.b64encode(icon_data).decode())

        # Настройка интерфейса
        self.setup_ui()

        # Подгружаем сохраненные настройки при старте приложения (если файл существует)
        self.load_config()

        # Обновляем ссылку для Telegram
        self.update_telegram_link_entry()

        # Автоподключение при старте (галочка по умолчанию выключена)
        if self.connect_on_start_var.get():
            # Даем tkinter шанс полностью отрисовать UI
            self.root.after(300, self.start_proxy)

        # Обработка закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_ui(self):
        """Создание пользовательского интерфейса"""

        # Главный фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Заголовок
        title = ttk.Label(main_frame, text="SSH SOCKS5 Proxy",
                          font=('Helvetica', 16, 'bold'))
        title.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # Поля ввода
        row = 1

        # Удаленный сервер
        ttk.Label(main_frame, text="Удаленный сервер:").grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.server_entry = ttk.Entry(main_frame, width=40)
        self.server_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.server_entry.insert(0, "example.com")
        row += 1

        # Порт SSH
        ttk.Label(main_frame, text="Порт SSH:").grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.port_entry = ttk.Entry(main_frame, width=40)
        self.port_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.port_entry.insert(0, "22")
        row += 1

        # Логин
        ttk.Label(main_frame, text="Логин:").grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(main_frame, width=40)
        self.username_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.username_entry.insert(0, "user")
        row += 1

        # Пароль
        ttk.Label(main_frame, text="Пароль:").grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(main_frame, width=40, show="*")
        self.password_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        row += 1

        # Локальный порт
        ttk.Label(main_frame, text="Локальный порт SOCKS5:").grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.local_port_entry = ttk.Entry(main_frame, width=40)
        self.local_port_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.local_port_entry.insert(0, "1080")
        self.local_port_entry.bind('<KeyRelease>', lambda e: self.update_telegram_link_entry())
        row += 1

        # Ссылка для Telegram
        ttk.Label(main_frame, text="Ссылка для Telegram:").grid(
            row=row, column=0, sticky=tk.W, pady=5)
        link_frame = ttk.Frame(main_frame)
        link_frame.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))

        self.telegram_link_entry = ttk.Entry(link_frame, width=30)
        self.telegram_link_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Кнопка открытия Telegram с иконкой
        if self.telegram_icon:
            tg_btn = tk.Button(
                link_frame,
                image=self.telegram_icon,
                command=self.open_telegram_link,
                relief=tk.FLAT,
                bd=0,
                highlightthickness=0,
                cursor="hand2",
                bg=self.root.cget("bg"),
                activebackground=self.root.cget("bg"),
            )

            # Подстраиваем фон кнопки под реальный фон окна после отрисовки
            def _fix_btn_bg(btn=tg_btn):
                try:
                    bg = self.root.winfo_rgb(self.root.cget("bg"))
                    hex_bg = "#{:02x}{:02x}{:02x}".format(bg[0] >> 8, bg[1] >> 8, bg[2] >> 8)
                    btn.config(bg=hex_bg, activebackground=hex_bg)
                except Exception:
                    pass

            self.root.after(50, _fix_btn_bg)
        else:
            tg_btn = ttk.Button(link_frame, text="✈️",
                                command=self.open_telegram_link, width=3)
        tg_btn.pack(side=tk.LEFT, padx=5)
        row += 1

        # Дополнительные опции
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=15)
        row += 1

        # Чекбоксы
        self.compression_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="Использовать сжатие (-C)",
                        variable=self.compression_var).grid(
            row=row, column=0, columnspan=2, sticky=tk.W, pady=5)
        row += 1

        self.verbose_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(main_frame, text="Подробный вывод (-v)",
                        variable=self.verbose_var).grid(
            row=row, column=0, columnspan=2, sticky=tk.W, pady=5)
        row += 1

        self.reconnect_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(main_frame, text="Переподключаться при обрыве связи",
                        variable=self.reconnect_var).grid(
            row=row, column=0, columnspan=2, sticky=tk.W, pady=5)
        row += 1

        self.connect_on_start_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            main_frame,
            text="Подключаться при старте приложения",
            variable=self.connect_on_start_var,
            command=self.save_config,
        ).grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=5)
        row += 1

        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)

        self.start_button = ttk.Button(button_frame, text="Запустить прокси",
                                       command=self.start_proxy, width=20)
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = ttk.Button(button_frame, text="Остановить прокси",
                                      command=self.stop_proxy, width=20,
                                      state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        row += 1

        # Статус
        self.status_label = ttk.Label(main_frame, text="Статус: Не запущено",
                                      font=('Helvetica', 11, 'bold'))
        self.status_label.grid(row=row, column=0, columnspan=2, pady=10)
        row += 1

        # Лог
        ttk.Label(main_frame, text="Лог:").grid(
            row=row, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        row += 1

        self.log_text = scrolledtext.ScrolledText(main_frame, height=15,
                                                  width=70, state=tk.DISABLED)
        self.log_text.grid(row=row, column=0, columnspan=2,
                           sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        main_frame.rowconfigure(row, weight=1)
        row += 1

        # Кнопка очистки лога
        ttk.Button(main_frame, text="Очистить лог",
                   command=self.clear_log).grid(
            row=row, column=0, columnspan=2, pady=5)

    def log(self, message):
        """Добавление сообщения в лог"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self._trim_log_if_needed()
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _trim_log_if_needed(self):
        """Ограничение максимального размера лога (~1МБ)."""
        try:
            content = self.log_text.get("1.0", tk.END)
            current_bytes = len(content.encode("utf-8"))
            if current_bytes <= self.max_log_bytes:
                return

            lines = content.splitlines(True)
            kept = []
            total = 0
            for line in reversed(lines):
                lb = len(line.encode("utf-8"))
                if total + lb > self.max_log_bytes:
                    break
                kept.append(line)
                total += lb
            kept.reverse()
            new_content = "".join(kept)

            self.log_text.delete("1.0", tk.END)
            self.log_text.insert(tk.END, new_content)
        except Exception:
            return

    def clear_log(self):
        """Очистка лога"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)

    def generate_telegram_link(self):
        """Генерация ссылки на прокси для Telegram"""
        port = self.local_port_entry.get().strip()
        if not port:
            port = "1080"
        return f"https://t.me/socks?server=localhost&port={port}"

    def copy_telegram_link(self):
        """Копирование ссылки в буфер обмена"""
        link = self.generate_telegram_link()
        self.root.clipboard_clear()
        self.root.clipboard_append(link)
        self.log(f"Ссылка скопирована в буфер: {link}")

    def open_telegram_link(self):
        """Открытие ссылки в Telegram"""
        port = self.local_port_entry.get().strip()
        if not port:
            port = "1080"
        # Используем tg:// схему для прямого открытия в Telegram
        tg_link = f"tg://socks?server=localhost&port={port}"
        try:
            subprocess.run(['open', tg_link], check=True)
            self.log(f"Открытие настроек прокси в Telegram: localhost:{port}")
        except Exception as e:
            link = self.generate_telegram_link()
            import webbrowser
            webbrowser.open(link)
            self.log(f"Открытие через браузер: {link}")

    def update_telegram_link_entry(self):
        """Обновление поля со ссылкой для Telegram"""
        link = self.generate_telegram_link()
        self.telegram_link_entry.delete(0, tk.END)
        self.telegram_link_entry.insert(0, link)

    def _parse_bool(self, value):
        """Преобразование строкового булева значения в bool."""
        if value is None:
            return None
        v = str(value).strip().lower()
        if v in ("1", "true", "yes", "y", "on"):
            return True
        if v in ("0", "false", "no", "n", "off"):
            return False
        return None

    def load_config(self):
        """Загрузка настроек из proxy_config.conf (если он есть)."""
        if not os.path.exists(self.config_path):
            return

        data = {}
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    data[k.strip()] = v.strip()
        except Exception as e:
            try:
                self.log(f"Не удалось загрузить конфиг: {e}")
            except Exception:
                pass
            return

        def set_entry(entry_widget, text):
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, text)

        if "SERVER" in data:
            set_entry(self.server_entry, data["SERVER"])
        if "SSH_PORT" in data:
            set_entry(self.port_entry, data["SSH_PORT"])
        if "USERNAME" in data:
            set_entry(self.username_entry, data["USERNAME"])
        if "LOCAL_PORT" in data:
            set_entry(self.local_port_entry, data["LOCAL_PORT"])

        compression = self._parse_bool(data.get("COMPRESSION"))
        if compression is not None:
            self.compression_var.set(compression)

        verbose = self._parse_bool(data.get("VERBOSE"))
        if verbose is not None:
            self.verbose_var.set(verbose)

        reconnect = self._parse_bool(data.get("RECONNECT_ON_BREAK"))
        if reconnect is not None:
            self.reconnect_var.set(reconnect)

        connect_on_start = self._parse_bool(data.get("CONNECT_ON_START"))
        if connect_on_start is not None:
            self.connect_on_start_var.set(connect_on_start)

        password = data.get("PASSWORD")
        if password:
            set_entry(self.password_entry, password)

        self.log("Конфиг proxy_config.conf загружен")
        self.update_telegram_link_entry()

    def save_config(self):
        """Сохранение текущих настроек в proxy_config.conf."""
        server = self.server_entry.get().strip()
        port = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        local_port = self.local_port_entry.get().strip()

        lines = [
            f"SERVER={server}",
            f"SSH_PORT={port}",
            f"USERNAME={username}",
            f"LOCAL_PORT={local_port}",
            f"COMPRESSION={'true' if self.compression_var.get() else 'false'}",
            f"VERBOSE={'true' if self.verbose_var.get() else 'false'}",
            f"RECONNECT_ON_BREAK={'true' if self.reconnect_var.get() else 'false'}",
            f"CONNECT_ON_START={'true' if self.connect_on_start_var.get() else 'false'}",
        ]
        if password:
            lines.insert(3, f"PASSWORD={password}")

        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            self.log("Настройки сохранены в proxy_config.conf")
        except Exception as e:
            self.log(f"Не удалось сохранить конфиг: {e}")

    def validate_inputs(self):
        """Валидация введенных данных"""
        server = self.server_entry.get().strip()
        port = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        local_port = self.local_port_entry.get().strip()

        if not server:
            messagebox.showerror("Ошибка", "Укажите адрес удаленного сервера")
            return False

        if not username:
            messagebox.showerror("Ошибка", "Укажите логин")
            return False

        try:
            port_num = int(port)
            if port_num < 1 or port_num > 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Порт SSH должен быть числом от 1 до 65535")
            return False

        try:
            local_port_num = int(local_port)
            if local_port_num < 1 or local_port_num > 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Локальный порт должен быть числом от 1 до 65535")
            return False

        return True

    def start_proxy(self):
        """Запуск SSH прокси"""
        if not self.validate_inputs():
            return

        if self.is_running:
            messagebox.showwarning("Внимание", "Прокси уже запущен")
            return

        self.user_stopped = False
        self.reconnect_attempt = 0

        server = self.server_entry.get().strip()
        port = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        local_port = self.local_port_entry.get().strip()

        self.save_config()

        cmd = [
            'ssh',
            '-D', local_port,
            '-N',
            '-p', port,
        ]

        if self.compression_var.get():
            cmd.append('-C')

        if not self.verbose_var.get():
            cmd.append('-q')
        else:
            cmd.append('-v')

        cmd.extend([
            '-o', 'StrictHostKeyChecking=no',
            '-o', 'UserKnownHostsFile=/dev/null',
        ])

        cmd.extend([
            '-o', f'ServerAliveInterval={self.connection_loss_timeout_seconds}',
            '-o', 'ServerAliveCountMax=1',
        ])

        cmd.append(f'{username}@{server}')

        self.log(f"Запуск SSH туннеля: {' '.join(cmd[:-3])} [credentials hidden]")

        self.last_cmd = cmd[:]
        self.last_password = password

        thread = threading.Thread(target=self._run_ssh, args=(cmd, password))
        thread.daemon = True
        thread.start()

    def _start_proxy_from_saved_params(self):
        """Запуск SSH прокси по сохраненным параметрам"""
        if self.ssh_process and self.ssh_process.poll() is None:
            return
        if not self.last_cmd:
            self.root.after(0, lambda: self.log(
                "Невозможно переподключиться: параметры не сохранены"))
            self.reconnect_in_progress = False
            return

        self.reconnect_in_progress = False
        self.user_stopped = False

        cmd = self.last_cmd[:]
        password = self.last_password
        self.reconnect_attempt += 1

        local_port = None
        ssh_port = None
        remote_target = cmd[-1] if cmd else ""
        for i in range(len(cmd) - 1):
            if cmd[i] == "-D":
                local_port = cmd[i + 1]
            elif cmd[i] == "-p":
                ssh_port = cmd[i + 1]

        self.root.after(0, lambda: self.log(
            f"Переподключение: попытка #{self.reconnect_attempt} | "
            f"server={remote_target} | ssh_port={ssh_port} | socks_port={local_port}"))

        thread = threading.Thread(target=self._run_ssh, args=(cmd, password))
        thread.daemon = True
        thread.start()

    def _run_ssh(self, cmd, password):
        """Выполнение SSH команды в фоне"""
        try:
            if password:
                try:
                    subprocess.run(['which', 'sshpass'],
                                   check=True,
                                   capture_output=True)
                    cmd = ['sshpass', '-p', password] + cmd
                    self.log("Использую sshpass для аутентификации")
                except subprocess.CalledProcessError:
                    self.root.after(0, lambda: self.log(
                        "ВНИМАНИЕ: sshpass не установлен. Установите через: brew install hudochenkov/sshpass/sshpass"))
                    self.root.after(0, lambda: self.log(
                        "Попытка подключения с интерактивным вводом пароля..."))

            self.ssh_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE,
                text=True
            )

            self.is_running = True
            self.reconnect_in_progress = False
            self.root.after(0, self._update_ui_running)
            self.root.after(0, lambda: self.log("SSH туннель запущен успешно"))
            self.root.after(0, lambda: self.log(
                f"SOCKS5 прокси доступен на localhost:{self.local_port_entry.get()}"))

            while self.is_running and self.ssh_process:
                if self.ssh_process.poll() is not None:
                    stderr = self.ssh_process.stderr.read()
                    if stderr:
                        self.root.after(0, lambda msg=stderr: self.log(f"Ошибка: {msg}"))
                    self.root.after(0, self._handle_ssh_exit)
                    break

        except Exception as e:
            self.is_running = False
            self.root.after(0, lambda: self.log(f"Ошибка запуска: {str(e)}"))
            self.root.after(0, self._update_ui_stopped)
            self.root.after(0, lambda: messagebox.showerror(
                "Ошибка", f"Не удалось запустить SSH туннель:\n{str(e)}"))

    def _handle_ssh_exit(self):
        """Обработка завершения SSH процесса"""
        if not self.is_running:
            return

        self.log("SSH туннель неожиданно завершился")
        self.ssh_process = None

        if self.reconnect_var.get() and not self.user_stopped:
            if self.reconnect_in_progress:
                return
            self.reconnect_in_progress = True
            self.root.after(0, self._update_ui_reconnecting)
            self.root.after(0, lambda: self.log(
                f"Переподключение через {self.reconnect_delay_seconds} сек..."))

            def worker():
                time.sleep(self.reconnect_delay_seconds)
                if self.user_stopped or not self.is_running:
                    return
                if not self.reconnect_var.get():
                    return
                self._start_proxy_from_saved_params()

            thread = threading.Thread(target=worker, daemon=True)
            thread.start()
        else:
            self.stop_proxy(manual=False)

    def stop_proxy(self, manual=True):
        """Остановка SSH прокси"""
        if not self.is_running:
            return

        self.user_stopped = manual
        self.reconnect_in_progress = False
        if manual:
            self.reconnect_attempt = 0

        self.log("Остановка SSH туннеля...")
        self.is_running = False

        if self.ssh_process:
            try:
                self.ssh_process.terminate()
                try:
                    self.ssh_process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.ssh_process.kill()
                    self.ssh_process.wait()

                self.log("SSH туннель остановлен")
            except Exception as e:
                self.log(f"Ошибка при остановке: {str(e)}")
            finally:
                self.ssh_process = None

        self._update_ui_stopped()

    def _update_ui_running(self):
        """Обновление UI при запущенном прокси"""
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_label.config(text="Статус: Запущено ✓", foreground="green")

        self.server_entry.config(state=tk.DISABLED)
        self.port_entry.config(state=tk.DISABLED)
        self.username_entry.config(state=tk.DISABLED)
        self.password_entry.config(state=tk.DISABLED)
        self.local_port_entry.config(state=tk.DISABLED)

    def _update_ui_reconnecting(self):
        """Обновление UI во время автопереподключения"""
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_label.config(text="Статус: Переподключение...", foreground="orange")

        self.server_entry.config(state=tk.DISABLED)
        self.port_entry.config(state=tk.DISABLED)
        self.username_entry.config(state=tk.DISABLED)
        self.password_entry.config(state=tk.DISABLED)
        self.local_port_entry.config(state=tk.DISABLED)

    def _update_ui_stopped(self):
        """Обновление UI при остановленном прокси"""
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Статус: Не запущено", foreground="black")

        self.server_entry.config(state=tk.NORMAL)
        self.port_entry.config(state=tk.NORMAL)
        self.username_entry.config(state=tk.NORMAL)
        self.password_entry.config(state=tk.NORMAL)
        self.local_port_entry.config(state=tk.NORMAL)

    def on_closing(self):
        """Обработка закрытия приложения"""
        if self.is_running:
            if messagebox.askokcancel("Выход",
                                      "SSH туннель все еще активен. Остановить и выйти?"):
                self.stop_proxy(manual=True)
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    root = tk.Tk()
    app = SSHProxyApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()