#!/bin/bash
# Умный лаунчер Aspia Host (Systemd Root Edition)

# 1. Проверяем, активен ли системный сервис root
if ! systemctl is-active --quiet aspia-host-service.service; then pkexec systemctl start aspia-host-service.service
    # Если нет, запускаем его через systemctl. 
    # Это безопасно и корректно вызовет стандартный запрос пароля Polkit в KDE.
   
    
    # Ждем 3 секунды, пока root-сервис инициализируется, прочитает конфиг и получит ID
    sleep 3
fi

# 2. Запускаем графический интерфейс от имени ТЕКУЩЕГО пользователя.
# Он автоматически подключится к root-сервису через сокет в /tmp/
exec /usr/bin/aspia_host "$@"
# Как только GUI закрыт (через "Выход" в трее) – останавливаем сервис снова через pkexec
pkexec systemctl stop aspia-host-service.service
