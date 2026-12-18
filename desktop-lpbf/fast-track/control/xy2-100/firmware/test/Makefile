# The core and the host hooks as a shared library for the ctypes tests (core.py builds it the same way).
CFLAGS = -std=c11 -O2 -Wall -Wextra -Werror -ffp-contract=off -fPIC -fsanitize=undefined -fsanitize-trap=undefined
build/libxy2core.so: ../core/xy2_core.c ../core/xy2_core.h host_plat.c
	mkdir -p build
	$(CC) $(CFLAGS) -I../core -shared -o $@ ../core/xy2_core.c host_plat.c -lm
clean:
	rm -rf build
