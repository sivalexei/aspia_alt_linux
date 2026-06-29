%define debug_package %{nil}
Name:           aspia
Version:        3.0.0
Release:        1
Summary:        Secure and reliable remote desktop software
Summary(ru):    Безопасное ПО для удалённого управления компьютерами
Group:          System/Demo/Console
License:        GPLv3
URL:            https://aspia.org/
Packager:       Siva Kun <sivakun@example.com>

Source0:        aspia-%{version}.tar.gz
Source1:        main.tar.gz
Source2:        inipp.tar.gz
Source3:        nayuki-qr-code-generator.tar.gz
Source4:        setup-cmake-configs.sh
Patch0:         aspia-remove-vcpkg.patch

BuildRequires:  cmake >= 3.30
BuildRequires:  gcc-c++
BuildRequires:  qt6-base-devel >= 6.0
BuildRequires:  qt6-svg-devel >= 6.0
BuildRequires:  qt6-tools-devel >= 6.0
BuildRequires:  qt6-declarative-devel >= 6.0
BuildRequires:  libprotobuf-devel >= 3.0
BuildRequires:  libvpx-devel >= 1.0
BuildRequires:  libopus-devel
BuildRequires:  libssl-devel >= 1.1
BuildRequires:  libzstd-devel
BuildRequires:  libcurl-devel
BuildRequires:  libyuv-devel
BuildRequires:  libenet-devel
BuildRequires:  libminiupnpc-devel
BuildRequires:  libjpeg-devel
BuildRequires:  libopenh264-devel
BuildRequires:  libgtest-devel
BuildRequires:  asio-devel
BuildRequires:  libsqlite3-devel
BuildRequires:  libicu-devel
BuildRequires:  tar
BuildRequires:  gzip

%description
Aspia is a secure and reliable remote desktop software for Windows,
macOS, Linux, Android and iOS.

This package provides both the client (aspia-console) for managing
remote hosts and the host service (aspia-host) for accepting
incoming connections.

%description -l ru
Aspia — безопасное и надёжное программное обеспечение для удалённого
управления компьютерами под Windows, macOS, Linux, Android и iOS.

Этот пакет содержит клиент aspia-console для управления удалёнными
хостами и службу aspia-host для приёма входящих подключений.

%package -n aspia-console
Summary:        Remote desktop client for managing hosts
Summary(ru):    Клиент для удалённого управления хостами
Group:          System/Demo/Console

%description -n aspia-console
Aspia client application for connecting to and managing remote hosts.

%description -n aspia-console -l ru
Клиентское приложение Aspia для подключения к удалённым хостам
и их управления.

%package -n aspia-host
Summary:        Remote desktop host service
Summary(ru):    Служба удалённого доступа к рабочему столу
Group:          System/Demo/Console
Requires:       systemd

%description -n aspia-host
Aspia host service that accepts incoming connections and provides
remote desktop access. Includes desktop agent, file transfer agent,
and systemd service unit.

%description -n aspia-host -l ru
Служба хоста Aspia, принимающая входящие подключения и предоставляющая
удалённый доступ к рабочему столу. Включает агент рабочего стола,
агент передачи файлов и systemd-юнит.

%prep
%setup -q -n aspia-%{version}
%patch0 -p1
tar xzf %{_sourcedir}/main.tar.gz
tar xzf %{_sourcedir}/inipp.tar.gz
tar xzf %{_sourcedir}/nayuki-qr-code-generator.tar.gz

%build
# %prep leaves us in BUILD/aspia-3.0.0, deps are siblings
cd ..

# Build libwebm into a staging prefix so aspia can find it during its build
cd libwebm-main
mkdir -p build && cd build
cmake .. \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DCMAKE_INSTALL_PREFIX=%{_prefix} \
  -DCMAKE_INSTALL_LIBDIR=%{_libdir} \
  -DCMAKE_INSTALL_INCLUDEDIR=%{_includedir}
cmake --build . --parallel %{?_smp_build_ncpus}
DESTDIR=%{_builddir}/staging cmake --install .
cd ../..

# Build nayuki QR code generator as static library
cd %{_builddir}/QR-Code-generator-master/cpp
g++ -O2 -fPIC -c qrcodegen.cpp -o qrcodegen.o
ar rcs libqrcodegen.a qrcodegen.o
cp libqrcodegen.a %{_builddir}/staging/usr/lib64/
cp qrcodegen.hpp %{_builddir}/staging/usr/include/
cd %{_builddir}

# Create cmake config wrappers for libs without native cmake support
# Also copy inipp.h to staging so find_path can locate it
mkdir -p %{_builddir}/staging/usr/include
cp %{_builddir}/inipp-master/inipp/inipp.h %{_builddir}/staging/usr/include/
bash %{_sourcedir}/setup-cmake-configs.sh "$(pwd)/aspia-%{version}" "$(pwd)/inipp-master" "$(pwd)/QR-Code-generator-master/cpp"

# Build aspia
cd aspia-%{version}
%cmake \
  -DCMAKE_PREFIX_PATH="$(pwd)/fake-cmake:%{_builddir}/staging" \
  -DCMAKE_MODULE_PATH="$(pwd)/fake-cmake" \
  -DCMAKE_INSTALL_LIBDIR=%{_libdir} \
  -DCMAKE_C_FLAGS="$(rpm --eval '%optflags') -fPIC" \
  -DCMAKE_CXX_FLAGS="$(rpm --eval '%optflags') -fPIC" \
  -DASPIA_USE_VCPKG=OFF

%cmake_build

%install
%cmake_install

# Relax ELF verification for aspia_host_core.so (X11 extension symbols resolved at runtime)
mkdir -p %buildroot/usr/lib/rpm/alt/
cat > %buildroot/usr/lib/rpm/alt/%name.verify-elf.skip <<'EOF'
./usr/lib64/libaspia_host_core.so
EOF

%files -n aspia-console
%doc LICENSE.md README.md
%{_bindir}/aspia_client
%{_datadir}/applications/aspia-client.desktop
%{_datadir}/icons/hicolor/*/apps/aspia_client.png

%files -n aspia-host
%{_bindir}/aspia_host
%{_bindir}/aspia_host_service
%{_bindir}/aspia_desktop_agent
%{_bindir}/aspia_file_agent
%{_libdir}/libaspia_host_core.so
%{_datadir}/applications/aspia-host.desktop
%{_datadir}/icons/hicolor/*/apps/aspia_host.png
%config(noreplace) %{_prefix}/lib/systemd/system/aspia-host-service.service

%changelog
* Sat Jun 27 2026 Siva Kun <sivakun@example.com> 3.0.0-1
- Initial ALT Linux p11 package (Nemorosa)
- Patched to use system packages instead of vcpkg
- Split into aspia-console and aspia-host subpackages
