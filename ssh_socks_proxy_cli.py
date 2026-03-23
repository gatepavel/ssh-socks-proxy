#!/usr/bin/env python3
"""
SSH SOCKS5 Proxy Manager - CLI версия
Приложение для создания локального SOCKS5 прокси через SSH туннель
"""

import argparse
import subprocess
import signal
import sys
import os
from datetime import datetime


class SSHProxyCLI:
    def __init__(self):
        self.ssh_process = None
        self.is_running = False
        
        # Обработка сигналов для корректного завершения
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def log(self, message, level="INFO"):
        """Логирование с временной меткой"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def signal_handler(self, signum, frame):
        """Обработка сигналов прерывания"""
        self.log("Получен сигнал прерывания, останавливаю прокси...", "WARN")
        self.stop_proxy()
        sys.exit(0)
    
    def validate_port(self, port, name):
        """Валидация номера порта"""
        try:
            port_num = int(port)
            if port_num < 1 or port_num > 65535:
                raise ValueError
            return port_num
        except ValueError:
            self.log(f"{name} должен быть числом от 1 до 65535", "ERROR")
            sys.exit(1)
    
    def start_proxy(self, args):
        """Запуск SSH прокси"""
        # Валидация портов
        ssh_port = self.validate_port(args.port, "Порт SSH")
        local_port = self.validate_port(args.local_port, "Локальный порт")
        
        # Формирование команды SSH
        cmd = [
            'ssh',
            '-D', str(local_port),  # Dynamic port forwarding (SOCKS5)
            '-N',                    # No remote command
            '-p', str(ssh_port),    # SSH port
        ]
        
        # Дополнительные опции
        if args.compression:
            cmd.append('-C')  # Compression
        
        if args.verbose:
            cmd.append('-v')  # Verbose mode
        else:
            cmd.append('-q')  # Quiet mode
        
        # Автоматическое принятие ключей
        if args.accept_keys:
            cmd.extend([
                '-o', 'StrictHostKeyChecking=no',
                '-o', 'UserKnownHostsFile=/dev/null',
            ])
        
        # Keep alive
        if args.keepalive:
            cmd.extend([
                '-o', 'ServerAliveInterval=60',
                '-o', 'ServerAliveCountMax=3',
            ])
        
        # Формирование адреса подключения
        connection = f'{args.username}@{args.server}'
        cmd.append(connection)
        
        # Логирование команды (без чувствительных данных)
        safe_cmd = ' '.join(cmd)
        self.log(f"Запуск SSH туннеля...")
        self.log(f"Команда: {safe_cmd}")
        
        try:
            # Если указан пароль, используем sshpass
            if args.password:
                try:
                    subprocess.run(['which', 'sshpass'], 
                                 check=True, 
                                 capture_output=True)
                    cmd = ['sshpass', '-p', args.password] + cmd
                    self.log("Использую sshpass для аутентификации")
                except subprocess.CalledProcessError:
                    self.log("sshpass не установлен. Установите через: brew install hudochenkov/sshpass/sshpass", "WARN")
                    self.log("Будет использован интерактивный ввод пароля...", "WARN")
            
            # Запуск процесса
            self.log(f"Создание SOCKS5 прокси на localhost:{local_port}")
            self.log(f"Подключение к {args.server}:{ssh_port} как {args.username}")
            
            self.ssh_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE,
                text=True
            )
            
            self.is_running = True
            self.log("✓ SSH туннель запущен успешно!", "SUCCESS")
            self.log(f"✓ SOCKS5 прокси доступен на localhost:{local_port}", "SUCCESS")
            self.log("Нажмите Ctrl+C для остановки")
            
            # Ожидание завершения процесса
            self.ssh_process.wait()
            
        except FileNotFoundError:
            self.log("SSH клиент не найден. Убедитесь, что SSH установлен.", "ERROR")
            sys.exit(1)
        except Exception as e:
            self.log(f"Ошибка запуска SSH туннеля: {str(e)}", "ERROR")
            sys.exit(1)
        finally:
            self.stop_proxy()
    
    def stop_proxy(self):
        """Остановка SSH прокси"""
        if self.ssh_process and self.is_running:
            self.log("Остановка SSH туннеля...")
            self.is_running = False
            
            try:
                self.ssh_process.terminate()
                try:
                    self.ssh_process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.ssh_process.kill()
                    self.ssh_process.wait()
                
                self.log("SSH туннель остановлен", "SUCCESS")
            except Exception as e:
                self.log(f"Ошибка при остановке: {str(e)}", "ERROR")


def main():
    parser = argparse.ArgumentParser(
        description='SSH SOCKS5 Proxy Manager - создание локального SOCKS5 прокси через SSH',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:

  # Базовое подключение
  %(prog)s myserver.com myuser -l 1080

  # С указанием пароля
  %(prog)s myserver.com myuser -l 1080 -P mypassword

  # С нестандартным SSH портом
  %(prog)s myserver.com myuser -p 2222 -l 1080

  # Со сжатием и подробным выводом
  %(prog)s myserver.com myuser -l 1080 -C -v

  # С автопринятием ключей и keep-alive
  %(prog)s myserver.com myuser -l 1080 -A -k

Эквивалент команды:
  ssh -D 1080 -N -C -q user@server
        """
    )
    
    # Обязательные аргументы
    parser.add_argument('server',
                       help='Адрес удаленного SSH сервера (например: example.com или 192.168.1.1)')
    parser.add_argument('username',
                       help='Имя пользователя для SSH подключения')
    
    # Опциональные аргументы
    parser.add_argument('-p', '--port',
                       type=str,
                       default='22',
                       help='Порт SSH сервера (по умолчанию: 22)')
    parser.add_argument('-l', '--local-port',
                       type=str,
                       required=True,
                       help='Локальный порт для SOCKS5 прокси (например: 1080)')
    parser.add_argument('-P', '--password',
                       help='Пароль для SSH (опционально, требуется sshpass)')
    
    # Флаги
    parser.add_argument('-C', '--compression',
                       action='store_true',
                       help='Использовать сжатие данных')
    parser.add_argument('-v', '--verbose',
                       action='store_true',
                       help='Подробный вывод (verbose mode)')
    parser.add_argument('-A', '--accept-keys',
                       action='store_true',
                       help='Автоматически принимать SSH ключи хоста')
    parser.add_argument('-k', '--keepalive',
                       action='store_true',
                       help='Включить keep-alive для поддержания соединения')
    
    args = parser.parse_args()
    
    # Создание и запуск прокси
    proxy = SSHProxyCLI()
    proxy.start_proxy(args)


if __name__ == "__main__":
    main()
