# The XY2-100 controller's firmware for the Pico 2 (RP2350) on issue 551's board.
#   cmake -S . -B build -DPICO_BOARD=pico2 -DPICO_SDK_PATH=/path/to/pico-sdk && cmake --build build
# The image is build/xy2_fw.uf2: hold BOOTSEL, plug in, copy it over (the firmware has no USB reset interface).
cmake_minimum_required(VERSION 3.13)
set(PICO_BOARD pico2 CACHE STRING "board")
include(pico_sdk_import.cmake)
project(xy2_fw C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()

add_executable(xy2_fw main.c ../core/xy2_core.c)
pico_generate_pio_header(xy2_fw ${CMAKE_CURRENT_LIST_DIR}/xy2_100.pio)
target_include_directories(xy2_fw PRIVATE ${CMAKE_CURRENT_LIST_DIR} ${CMAKE_CURRENT_LIST_DIR}/../core)
target_compile_options(xy2_fw PRIVATE -Wall -Wextra -Werror -ffp-contract=off)
target_compile_definitions(xy2_fw PRIVATE
    # core 1's frame path in SRAM (.time_critical sections), so flash writes and XIP misses can't stall it
    XY2_HOT=__attribute__\(\(section\(\".time_critical.xy2\"\)\)\)
    # USB: CDC for the packets and nothing else (PROTOCOL.md §1: no reset interface, no 1200-baud reset)
    PICO_STDIO_USB_ENABLE_RESET_VIA_VENDOR_INTERFACE=0
    PICO_STDIO_USB_ENABLE_RESET_VIA_BAUD_RATE=0
    PICO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS=0
    PICO_STDIO_DEFAULT_CRLF=0
    # a reply the host doesn't read is dropped after 2 ms, not 500 (the 1 ms tick and the heartbeat wait on it)
    PICO_STDIO_USB_STDOUT_TIMEOUT_US=2000
    PICO_STACK_SIZE=0x1000
    PICO_CORE1_STACK_SIZE=0x1000)
target_link_libraries(xy2_fw pico_stdlib pico_stdio_usb pico_multicore pico_flash hardware_pio hardware_dma
    hardware_flash hardware_watchdog)
pico_enable_stdio_usb(xy2_fw 1)
pico_enable_stdio_uart(xy2_fw 0)
pico_add_extra_outputs(xy2_fw)
