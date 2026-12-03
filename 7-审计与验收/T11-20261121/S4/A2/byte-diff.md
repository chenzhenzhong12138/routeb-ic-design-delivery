# S4-A2 · 那 6 个字节到底是什么（语义定位）

    task_id: S4-A2   round: 0   生成: 2026-11-22T21:05+08:00
    对象: C0（父版裸建 combo_nano.c, 45,996 B, sha 026855f44d763dc6…）vs 12 题归档 sim_rom.init 解码后的 45,996 B

## 0. 结论（两句）

1. **2 个代码字节 = `COURSE_NANO_PROMPT_TOKENS` 的两个立即数**，即「当题 prompt 的 token 个数」；
   12 题里它的取值 4/6/7/9/10/11 各不相同，与 `image-manifest.json.prompt_tokens` 的长度**逐题相等（12/12）**。
2. **末尾 4 字节 = CRC32（zlib/IEEE 反射）小端**，覆盖前 45,992 B；13/13 复现（C0 + 12 题归档 rom 全部命中）。

因此 A 包「6 字节全在字符串里」的描述不成立：这 6 字节里 **2 个是 `.text` 指令立即数**，4 个是**校验和尾**。
A 包 P2 的 FAIL（用 C0/C-norm 的 rom 跑当题 mem）**归因于用了错题的 prompt_tokens（9），不是冷存 mem 后置**。

## 1. rom 偏移 ↔ 地址的对应（先把这一步钉死）

    bios.bin 由 litex make 产出，是 objcopy -O binary 的 LMA 布局：
      .text   LMA 0x00000000  文件偏移 0（.text 在 ELF 内 file off = 0x94，那是 ELF 头，不是 bin 偏移）
      …        …              …
      .data   LMA 0x0000B268  →  文件末尾段止于 0xB3A8 = 45,992
      末尾 4 B（0xB3A8..0xB3AB）= CRC32 尾 → 总长 45,996
    结论：.text 内 rom 偏移 == VMA（两者相等，不是「VMA 直接当偏移」的猜测：已用 objcopy -O binary -j .text 与 bios.bin 前 32,436 B 逐字节相同验证）

## 2. 差异字节 1：0x29B2（`li a1,9` 的立即数字节）

    C0    0x29B0: 93 05 90 00  →  word 0x00900593  →  addi a1,zero,9   (objdump 显示 li a1,9)
    归档  0x29B0: 93 05 60 00  →  word 0x00600593  →  addi a1,zero,6   (q00)
    位置：student_mini_native_session @0x2728，size 0x5A8（0x29B0 落在函数体内）
    源码（build/C0/course/integration/litex/native_nano_bios/student_mini_native_session.c:65）：
        printf("STUDENT_NATIVE_CPU_BEGIN prompt_tokens=%u max_tokens=12\n",COURSE_NANO_PROMPT_TOKENS);
    → 这条指令把 COURSE_NANO_PROMPT_TOKENS 作为 printf 的 %u 实参压进 a1。旧值 9 / q00 新值 6。

## 3. 差异字节 2：0x29F6（`li a2,9` 的立即数字节）

    C0    0x29F4: 13 06 90 00  →  word 0x00900613  →  addi a2,zero,9   (li a2,9)
    归档  0x29F4: 13 06 60 00  →  word 0x00600613  →  addi a2,zero,6   (q00)
    源码（同一文件 :68）：
        int status=mini_native_generate(&model,
            (const uint32_t *)(image+COURSE_NANO_SEGMENT_PROMPT_TOKENS_U32_OFFSET),
            COURSE_NANO_PROMPT_TOKENS,&backend,result);
    → 这条指令把 prompt token 个数作为 mini_native_generate 的第 3 个实参（a2）。旧值 9 / q00 新值 6。

**语义**：同一个编译期常量 `COURSE_NANO_PROMPT_TOKENS`（由当题 image 生成的头文件写死）出现两次；
它决定「从 image 的 prompt_tokens 段取几个 token 喂给模型」。取多了 = 把权重/后续段当 prompt，生成起点就错。

## 4. 末尾 4 字节：算法已定位

对前 45,992 B 试了 9 种候选（zlib.crc32 的 LE/BE、adler32、sha256 首/末 4 B、8 位和、32 位字和、md5 首 4 B）：

    C0        trailer c44b977b  ← 唯一命中 crc32_le
    q00..q11  12/12 命中 crc32_le（q00 46e9c68f、q02 6cb160e7、q03 53c595bb、q06 ee133113、q07 fb3f6227、q08 c44b977b …）

结论：`trailer = zlib.crc32(bios[0:45992]) 小端 4 字节`，12 题 + C0 共 13/13 命中，无一例外。

## 5. q08 对照（题目要求：它的 rom 与 C0 逐字节相同）

    q08 归档 rom 与 C0 差异字节 = 0（逐字节相同）
    q08 image-manifest.prompt_tokens = [1,2,87,47,26,12,26,111,3] → 长度 9
    C0 的构建常量 COURSE_NANO_PROMPT_TOKENS = 9
    → 自洽：q08 的 prompt 恰好 9 个 token，所以它的 rom 与基线构建逐字节相同，CRC 也是 c44b977b。

## 6. 12 题的取值表（只引用归档已有的量，未发明常量）

| 题 | manifest prompt_tokens 长度 | 归档 rom 的两个立即数 | 归档 CPU_BEGIN 行 | 生成 token 数 |
|---|---:|---|---|---:|
| q00 | 6 | 6,6 | prompt_tokens=6 | 4 |
| q01 | 6 | 6,6 | prompt_tokens=6 | 4 |
| q02 | 4 | 4,4 | prompt_tokens=4 | 4 |
| q03 | 7 | 7,7 | prompt_tokens=7 | 7 |
| q04 | 7 | 7,7 | prompt_tokens=7 | 7 |
| q05 | 7 | 7,7 | prompt_tokens=7 | 7 |
| q06 | 11 | 11,11 | prompt_tokens=11 | 11 |
| q07 | 10 | 10,10 | prompt_tokens=10 | 11 |
| q08 | 9 | 9,9 | prompt_tokens=9 | 11 |
| q09 | 10 | 10,10 | prompt_tokens=10 | 5 |
| q10 | 10 | 10,10 | prompt_tokens=10 | 5 |
| q11 | 7 | 7,7 | prompt_tokens=7 | 5 |

三个独立来源（manifest 长度、rom 字节、归档 console 的 CPU_BEGIN 行）**逐题三方一致 12/12**。
