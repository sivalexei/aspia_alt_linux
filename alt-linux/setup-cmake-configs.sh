#!/bin/bash
# Creates Find*.cmake modules and cmake config wrappers for ALT Linux.
# Usage: setup-cmake-configs.sh <aspia_source_dir> <inipp_dir> <nayuki_dir>
set -e

BASE_DIR="${1:-.}"
INIPP_DIR="${2:-}"
NAYUKI_DIR="${3:-}"
CMAKE_DIR="$BASE_DIR/fake-cmake"

rm -rf "$CMAKE_DIR"
mkdir -p "$CMAKE_DIR"

LIBDIR="/usr/lib64"
[ -d /usr/lib64 ] || LIBDIR="/usr/lib"

STAGING_DIR="$BASE_DIR/../staging"

###############################################################################
# Find modules (for find_package without CONFIG, module-mode search)
###############################################################################

cat > "$CMAKE_DIR/Findasio.cmake" <<EOF
if(NOT TARGET asio::asio)
    add_library(asio::asio INTERFACE IMPORTED)
    set_target_properties(asio::asio PROPERTIES
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include"
        INTERFACE_COMPILE_DEFINITIONS "ASIO_STANDALONE")
endif()
set(asio_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findlibyuv.cmake" <<EOF
if(NOT TARGET yuv)
    add_library(yuv SHARED IMPORTED)
    set_target_properties(yuv PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libyuv.so"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include")
endif()
set(libyuv_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findminiupnpc.cmake" <<EOF
if(NOT TARGET miniupnpc::miniupnpc)
    add_library(miniupnpc::miniupnpc SHARED IMPORTED)
    set_target_properties(miniupnpc::miniupnpc PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libminiupnpc.so"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include")
endif()
set(miniupnpc_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/FindOpus.cmake" <<EOF
if(NOT TARGET Opus::opus)
    add_library(Opus::opus SHARED IMPORTED)
    set_target_properties(Opus::opus PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libopus.so"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include/opus")
endif()
set(Opus_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findlibvpx.cmake" <<EOF
if(NOT TARGET vpx::vpx)
    add_library(vpx::vpx SHARED IMPORTED)
    set_target_properties(vpx::vpx PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libvpx.so"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include")
endif()
set(libvpx_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findlibwebm.cmake" <<EOF
if(NOT TARGET webm::libwebm)
    add_library(webm::libwebm STATIC IMPORTED)
    set_target_properties(webm::libwebm PROPERTIES
        IMPORTED_LOCATION "$STAGING_DIR/$LIBDIR/libwebm.a"
        INTERFACE_INCLUDE_DIRECTORIES "$STAGING_DIR/usr/include")
endif()
set(libwebm_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findenet.cmake" <<EOF
if(NOT TARGET enet::enet)
    add_library(enet::enet SHARED IMPORTED)
    set_target_properties(enet::enet PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libenet.so"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include")
endif()
set(enet_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findzstd.cmake" <<EOF
if(NOT TARGET zstd::libzstd)
    add_library(zstd::libzstd SHARED IMPORTED)
    set_target_properties(zstd::libzstd PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libzstd.so"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include")
endif()
if(NOT TARGET zstd::libzstd_static)
    add_library(zstd::libzstd_static STATIC IMPORTED)
    set_target_properties(zstd::libzstd_static PROPERTIES
        IMPORTED_LOCATION "$LIBDIR/libzstd.a"
        INTERFACE_INCLUDE_DIRECTORIES "/usr/include")
endif()
set(zstd_FOUND TRUE)
EOF

cat > "$CMAKE_DIR/Findnayuki-qr-code-generator.cmake" <<EOF
if(NOT TARGET nayuki-qr-code-generator::nayuki-qr-code-generator)
    add_library(nayuki-qr-code-generator::nayuki-qr-code-generator STATIC IMPORTED)
    set_target_properties(nayuki-qr-code-generator::nayuki-qr-code-generator PROPERTIES
        IMPORTED_LOCATION "$STAGING_DIR/$LIBDIR/libqrcodegen.a"
        INTERFACE_INCLUDE_DIRECTORIES "$STAGING_DIR/usr/include")
endif()
set(nayuki-qr-code-generator_FOUND TRUE)
EOF

echo "$CMAKE_DIR"
