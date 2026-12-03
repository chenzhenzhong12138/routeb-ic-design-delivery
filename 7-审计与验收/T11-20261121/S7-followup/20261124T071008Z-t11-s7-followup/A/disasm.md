# S7F-A · disasm / 符号表（nm -n -S --defined-only，type 取第 3 列）

> 修正记录：S7/A/build-commands.md 里按第 4 列筛 t/T 的写法筛的是名字列，是错的；
> 正确做法是解析后取 p[2]（type 在第 3 列）。本轮 nm 解析一律取 p[2]，并断言表 >100 行、热函数存在。

## C0（rom_bytes=45996, bios_sha256=026855f44d763dc6）

- 符号表行数：204（>100）
- student_mini_native_session：addr=0x00002728 size=0x5a8
- quantize：addr=0x00002ef8 size=0x1e0；全 .text 调用点 6 处，分布 {'matmul': 1, 'mini_native_generate': 5}；其中 session 内 0 处
- matmul：addr=0x0000377c size=0x11c；全 .text 调用点 9 处，分布 {'mini_native_generate': 9}
- matmul_q：不存在
- mini_native_scalar_expert：0x000030d8 size=0x224
- 热函数按地址次序：

    - 0x00002728    1448 B  student_mini_native_session
    - 0x000030d8     548 B  mini_native_scalar_expert
    - 0x00002cd0     184 B  expert
    - 0x0000377c     284 B  matmul
    - 0x00002ef8     480 B  quantize

## Q0（rom_bytes=46196, bios_sha256=f19bdb6352b4ce05）

- 符号表行数：206（>100）
- student_mini_native_session：addr=0x00002728 size=0x5a8
- quantize：addr=0x00002ef8 size=0x1e0；全 .text 调用点 7 处，分布 {'matmul': 1, 'mini_native_generate': 6}；其中 session 内 0 处
- matmul：addr=0x000034b0 size=0x118；全 .text 调用点 3 处，分布 {'mini_native_generate': 3}
- matmul_q：matmul_q.constprop.0(0x00003c6c,0xd0)
- mini_native_scalar_expert：0x000035c8 size=0x224
- 热函数按地址次序：

    - 0x00002728    1448 B  student_mini_native_session
    - 0x000035c8     548 B  mini_native_scalar_expert
    - 0x00002cd0     184 B  expert
    - 0x000034b0     280 B  matmul
    - 0x00002ef8     480 B  quantize
    - 0x00003c6c     208 B  matmul_q.constprop.0

## A0（rom_bytes=46132, bios_sha256=125210f59af14f93）

- 符号表行数：204（>100）
- student_mini_native_session：addr=0x00002728 size=0x5a8
- quantize：addr=0x00002ef8 size=0x1e0；全 .text 调用点 6 处，分布 {'matmul': 1, 'mini_native_generate': 5}；其中 session 内 0 处
- matmul：addr=0x00003804 size=0x11c；全 .text 调用点 9 处，分布 {'mini_native_generate': 9}
- matmul_q：不存在
- mini_native_scalar_expert：0x000030d8 size=0x2ac
- 热函数按地址次序：

    - 0x00002728    1448 B  student_mini_native_session
    - 0x000030d8     684 B  mini_native_scalar_expert
    - 0x00002cd0     184 B  expert
    - 0x00003804     284 B  matmul
    - 0x00002ef8     480 B  quantize

## M0（rom_bytes=46332, bios_sha256=5aa7a54dcdb66845）

- 符号表行数：206（>100）
- student_mini_native_session：addr=0x00002728 size=0x5a8
- quantize：addr=0x00002ef8 size=0x1e0；全 .text 调用点 7 处，分布 {'matmul': 1, 'mini_native_generate': 6}；其中 session 内 0 处
- matmul：addr=0x000034b0 size=0x118；全 .text 调用点 3 处，分布 {'mini_native_generate': 3}
- matmul_q：matmul_q.constprop.0(0x00003cf4,0xd0)
- mini_native_scalar_expert：0x000035c8 size=0x2ac
- 热函数按地址次序：

    - 0x00002728    1448 B  student_mini_native_session
    - 0x000035c8     684 B  mini_native_scalar_expert
    - 0x00002cd0     184 B  expert
    - 0x000034b0     280 B  matmul
    - 0x00002ef8     480 B  quantize
    - 0x00003cf4     208 B  matmul_q.constprop.0

## 符号命名规则（r1 补记）

matmul_q 在本工具链（riscv64-unknown-elf-gcc 13.2.0）下被编译器常量化成 clone，**真实符号名是 matmul_q.constprop.0**：Q0 在 0x00003c6c、size 0xd0；M0 在 0x00003cf4、size 0xd0。C0/A0 里没有该符号。

因此所有断言与统计一律按**前缀**匹配（name == matmul_q 或 name.startswith(matmul_q.)），而不是按全名 matmul_q：写死全名会把真实存在的克隆误报成缺失。
这是**符号命名事实的披露**，不是判据放宽——判据仍是「该函数存在且可定位」，地址与尺寸照实登记在 symbols-*.csv 里。
