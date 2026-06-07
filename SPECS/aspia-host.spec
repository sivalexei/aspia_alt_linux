Name:           aspia-host
Version:        2.7.0
Release:        alt13%{?dist}
Summary:        Aspia Host for Linux (Remote Desktop and Administration)
License:        GPLv3
Group:          Networking/Remote access
URL:            https://github.com/dchapyshev/aspia
Source0:        %{name}-%{version}-alt-patched.tar.gz
Source1:        aspia-host-launcher.sh

BuildRequires:  cmake >= 3.16
BuildRequires:  gcc-c++
BuildRequires:  qt6-base-devel
BuildRequires:  qt6-tools
BuildRequires:  libzstd-devel
BuildRequires:  libssl-devel
BuildRequires:  libprotobuf-devel
BuildRequires:  libcurl-devel
BuildRequires:  libicu-devel
BuildRequires:  zlib-devel
BuildRequires:  libX11-devel
BuildRequires:  libXext-devel
BuildRequires:  libXfixes-devel
BuildRequires:  libXdamage-devel
BuildRequires:  libXrandr-devel
BuildRequires:  libXtst-devel
BuildRequires:  libXi-devel
BuildRequires:  libcups-devel

Requires:       polkit
Requires:       systemd

%description
Aspia Host service for Linux with full Polkit integration.
- Automatically starts on boot via systemd
- Configuration via GUI with admin password prompt
- Proper JSON config with router settings
- Smart launcher ensures service is running before GUI
- When exiting from tray, service stops with password confirmation

%prep
%setup -q -n aspia

# Исправляем пути установки библиотек с lib на lib64
find . -name "CMakeLists.txt" -exec sed -i 's|DESTINATION lib\b|DESTINATION lib64|g' {} \;

# Добавляем зависимости X11 для прохождения verify-elf
echo 'target_link_libraries(aspia_host_core PRIVATE X11 Xtst Xi Xfixes Xdamage Xrandr Xext)' >> source/host/CMakeLists.txt

%build
mkdir -p build
cd build
cmake -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=%{_prefix} \
      ..
make %{?_smp_mflags}

%install
cd build
make install DESTDIR=%{buildroot}

# Исправляем путь для systemd unit файлов
if [ -d "%{buildroot}/usr/lib64/systemd/system" ]; then
    mkdir -p %{buildroot}%{_unitdir}
    mv %{buildroot}/usr/lib64/systemd/system/* %{buildroot}%{_unitdir}/ 2>/dev/null || true
    rm -rf %{buildroot}/usr/lib64/systemd
fi

# Создаём директорию для конфигурации
mkdir -p %{buildroot}/etc/aspia

# ПРАВИЛЬНЫЙ JSON конфиг (с вложенным router)
cat > %{buildroot}/etc/aspia/host.json << 'JSONEOF'
{
    "port": 8050,
    "router": {
        "address": "172.222.222.107",
        "port": 8060,
        "enabled": true
    }
}
JSONEOF

# Права: root:users, 0664 – служба сможет записать host_id
chmod 0664 %{buildroot}/etc/aspia/host.json
chmod 0775 %{buildroot}/etc/aspia

# Устанавливаем умный лаунчер
install -m 755 %{SOURCE1} %{buildroot}/usr/bin/aspia_host_launcher

# === POLKIT ПРАВИЛО (запрос пароля для остановки/запуска сервиса) ===
mkdir -p %{buildroot}/usr/share/polkit-1/actions
cat > %{buildroot}/usr/share/polkit-1/actions/ru.aspia.host.policy << 'POLKIT'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE policyconfig PUBLIC
 "-//freedesktop//DTD PolicyKit Policy Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/PolicyKit/1/policyconfig.dtd">
<policyconfig>
  <action id="ru.aspia.host.manage-service">
    <description>Manage Aspia Host service</description>
    <message>Authentication is required to start or stop Aspia Host service</message>
    <defaults>
      <allow_any>auth_admin</allow_any>
      <allow_inactive>auth_admin</allow_inactive>
      <allow_active>auth_admin_keep</allow_active>
    </defaults>
  </action>
</policyconfig>
POLKIT

# Исправляем ярлыки .desktop: заменяем Exec на наш лаунчер
find %{buildroot} -name "aspia-host.desktop" -exec sed -i 's|^Exec=.*|Exec=/usr/bin/aspia_host_launcher|' {} \;

# Перемещаем .desktop из /usr/local в стандартную папку
if [ -d "%{buildroot}/usr/local/share/applications" ]; then
    mkdir -p %{buildroot}%{_datadir}/applications
    mv %{buildroot}/usr/local/share/applications/*.desktop %{buildroot}%{_datadir}/applications/ 2>/dev/null || true
    rmdir %{buildroot}/usr/local/share/applications 2>/dev/null || true
fi

%post
# Если конфиг отсутствует (первая установка) – создаём с правильными настройками
if [ ! -f /etc/aspia/host.json ]; then
    cat > /etc/aspia/host.json << 'JSONEOF'
{
    "port": 8050,
    "router": {
        "address": "172.222.222.107",
        "port": 8060,
        "enabled": true
    }
}
JSONEOF
fi

# Выставляем правильные права и владельца
chown root:users /etc/aspia/host.json
chmod 0664 /etc/aspia/host.json
chmod 0775 /etc/aspia

# Включаем и запускаем systemd сервис (при загрузке будет стартовать)
systemctl enable aspia-host-service.service 2>/dev/null || true
systemctl start aspia-host-service.service 2>/dev/null || true

# Обновляем кэш приложений
update-desktop-database %{_datadir}/applications >/dev/null 2>&1 || true

/sbin/ldconfig

%preun
if [ $1 -eq 0 ]; then
    # Остановка сервиса перед удалением пакета
    systemctl stop aspia-host-service.service 2>/dev/null || true
    systemctl disable aspia-host-service.service 2>/dev/null || true
    # Убиваем возможные запущенные процессы
    pkill aspia_host_service 2>/dev/null || true
    pkill aspia_host 2>/dev/null || true
fi

%postun
/sbin/ldconfig
update-desktop-database %{_datadir}/applications >/dev/null 2>&1 || true

%files
%defattr(-,root,root,-)
%doc README.md
/usr/bin/aspia_host_launcher
%{_bindir}/aspia_host
%{_bindir}/aspia_host_service
%{_bindir}/aspia_desktop_agent
%{_bindir}/aspia_file_transfer_agent
%{_libdir}/libaspia_host_core.so
%{_unitdir}/aspia-host-service.service
%{_datadir}/applications/aspia-host.desktop
/usr/share/polkit-1/actions/ru.aspia.host.policy
%dir /etc/aspia
%config(noreplace) /etc/aspia/host.json

%changelog
* Sun Jun 07 2026 ALT Linux Team <team@altlinux.org> 2.7.0-alt13
- Full Polkit integration – password prompt for settings and exit
- Smart launcher with pkexec for service management
- Correct JSON structure (router object) and permissions 0664 root:users
- Systemd service enabled by default
