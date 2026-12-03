00000a48 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt>:
     a48:      	addi	sp, sp, -0x1c0
     a4c:      	sw	ra, 0x1bc(sp)
     a50:      	sw	s0, 0x1b8(sp)
     a54:      	sw	s1, 0x1b4(sp)
     a58:      	sw	s2, 0x1b0(sp)
     a5c:      	sw	s3, 0x1ac(sp)
     a60:      	sw	s4, 0x1a8(sp)
     a64:      	sw	s5, 0x1a4(sp)
     a68:      	sw	s6, 0x1a0(sp)
     a6c:      	sw	s7, 0x19c(sp)
     a70:      	sw	s8, 0x198(sp)
     a74:      	sw	s9, 0x194(sp)
     a78:      	sw	s10, 0x190(sp)
     a7c:      	sw	s11, 0x18c(sp)
     a80:      	fsw	fs0, 0x188(sp)
     a84:      	fsw	fs1, 0x184(sp)
     a88:      	fsw	fs2, 0x180(sp)
     a8c:      	fsw	fs3, 0x17c(sp)
     a90:      	sw	a5, 0x5c(sp)
     a94:      	li	a0, -0x1
     a98:      	beqz	a2, 0xa98 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x50>
     a9c:      	bltu	a3, a2, 0xa9c <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x54>
     aa0:      	sw	a1, 0x48(sp)
     aa4:      	sw	a4, 0x20(sp)
     aa8:      	li	a1, 0x20
     aac:      	bltu	a1, a3, 0xaac <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x64>
     ab0:      	fmv.s	fs0, fa2
     ab4:      	fmv.s	fs1, fa1
     ab8:      	fmv.s	fs2, fa0
     abc:      	li	t0, 0x0
     ac0:      	lw	a5, 0x1c0(sp)
     ac4:      	sub	a0, a3, a2
     ac8:      	addi	a1, a6, 0x1
     acc:      	sw	a1, 0x44(sp)
     ad0:      	addi	a1, a6, 0x2
     ad4:      	sw	a1, 0x40(sp)
     ad8:      	addi	a1, a6, 0x3
     adc:      	sw	a1, 0x3c(sp)
     ae0:      	addi	a7, a7, 0x3
     ae4:      	sw	a7, 0x38(sp)
     ae8:      	addi	a1, a6, 0x4
     aec:      	sw	a1, 0x34(sp)
     af0:      	addi	a1, a6, 0x5
     af4:      	sw	a1, 0x30(sp)
     af8:      	addi	a1, a6, 0x6
     afc:      	sw	a1, 0x2c(sp)
     b00:      	addi	a1, a6, 0x7
     b04:      	sw	a1, 0x28(sp)
     b08:      	slli	a3, a3, 0x2
     b0c:      	slli	a1, a2, 0x2
     b10:      	addi	s11, sp, 0xfc
     b14:      	lui	a4, 0x37800
     b18:      	lui	s2, 0x8
     b1c:      	lui	s10, 0x10
     b20:      	addi	a7, a0, 0x1
     b24:      	sub	a3, a3, a1
     b28:      	fmv.w.x	fs3, a4
     b2c:      	addi	a3, a3, 0x4
     b30:      	sw	a3, 0x24(sp)
     b34:      	addi	s10, s10, -0x2
     b38:      	addi	s0, sp, 0xbc
     b3c:      	sw	a5, 0x14(sp)
     b40:      	sw	a5, 0x54(sp)
     b44:      	sw	a7, 0x70(sp)
     b48:      	sw	a6, 0x1c(sp)
     b4c:      	sw	a2, 0x18(sp)
     b50:      	sw	a7, 0x10(sp)
     b54:      	slli	a0, t0, 0x4
     b58:      	sw	a0, 0x50(sp)
     b5c:      	add	s8, a7, t0
     b60:      	slli	s1, t0, 0x2
     b64:      	sw	t0, 0x4c(sp)
     b68:      	beqz	s8, 0xb68 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x120>
     b6c:      	sw	s8, 0x58(sp)
     b70:      	li	s3, 0x0
     b74:      	lw	s4, 0x24(sp)
     b78:      	sw	s1, 0xc(sp)
     b7c:      	add	s4, s4, s1
     b80:      	slli	s7, t0, 0x3
     b84:      	addi	s5, sp, 0xbc
     b88:      	add	s4, s11, s4
     b8c:      	add	a6, a6, s7
     b90:      	sw	a6, 0x6c(sp)
     b94:      	lw	a0, 0x44(sp)
     b98:      	add	a0, a0, s7
     b9c:      	sw	a0, 0x68(sp)
     ba0:      	lw	a0, 0x40(sp)
     ba4:      	add	a0, a0, s7
     ba8:      	sw	a0, 0x64(sp)
     bac:      	lw	a0, 0x3c(sp)
     bb0:      	add	a0, a0, s7
     bb4:      	sw	a0, 0x60(sp)
     bb8:      	lw	s11, 0x34(sp)
     bbc:      	add	s11, s11, s7
     bc0:      	lw	s1, 0x30(sp)
     bc4:      	add	s1, s1, s7
     bc8:      	lw	s6, 0x2c(sp)
     bcc:      	add	s6, s6, s7
     bd0:      	lw	a0, 0x28(sp)
     bd4:      	add	s7, a0, s7
     bd8:      	addi	s8, sp, 0xfc
     bdc:      	lw	s9, 0x38(sp)
     be0:      	lw	a0, 0x6c(sp)
     be4:      	lb	a0, 0x0(a0)
     be8:      	lw	a1, 0x68(sp)
     bec:      	lb	a1, 0x0(a1)
     bf0:      	lw	a2, 0x64(sp)
     bf4:      	lb	a2, 0x0(a2)
     bf8:      	lw	a3, 0x60(sp)
     bfc:      	lb	a3, 0x0(a3)
     c00:      	lb	a4, -0x3(s9)
     c04:      	lb	a5, -0x2(s9)
     c08:      	lb	a6, -0x1(s9)
     c0c:      	lb	a7, 0x0(s9)
     c10:      	lb	t0, 0x0(s11)
     c14:      	lb	t1, 0x0(s1)
     c18:      	lb	t2, 0x0(s6)
     c1c:      	lb	t3, 0x0(s7)
     c20:      	mul	a0, a4, a0
     c24:      	mul	a1, a5, a1
     c28:      	mul	a2, a6, a2
     c2c:      	mul	a3, a7, a3
     c30:      	lb	a4, 0x1(s9)
     c34:      	lb	a5, 0x2(s9)
     c38:      	lb	a6, 0x3(s9)
     c3c:      	lb	a7, 0x4(s9)
     c40:      	mul	a4, a4, t0
     c44:      	mul	a5, a5, t1
     c48:      	mul	a6, a6, t2
     c4c:      	add	a0, a1, a0
     c50:      	add	a2, a3, a2
     c54:      	add	a4, a5, a4
     c58:      	add	a0, a2, a0
     c5c:      	add	a4, a6, a4
     c60:      	sw	s3, 0x0(s8)
     c64:      	add	a0, a4, a0
     c68:      	mul	a1, a7, t3
     c6c:      	add	a0, a1, a0
     c70:      	fmv.s	fa0, fs1
     c74:      	mv	a1, s5
     c78:      	auipc	ra, 0x0
     c7c:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x230>
     c80:      	bnez	a0, 0xc80 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x238>
     c84:      	addi	s3, s3, 0x1
     c88:      	addi	s5, s5, 0x2
     c8c:      	addi	s8, s8, 0x4
     c90:      	addi	s9, s9, 0x8
     c94:      	lw	a0, 0x70(sp)
     c98:      	bne	a0, s3, 0xc98 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x250>
     c9c:      	lw	a0, 0x48(sp)
     ca0:      	beqz	a0, 0xca0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x258>
     ca4:      	li	a0, 0x0
     ca8:      	addi	a1, sp, 0x100
     cac:      	addi	s11, sp, 0xfc
     cb0:      	lw	s8, 0x58(sp)
     cb4:      	lw	s1, 0xc(sp)
     cb8:      	j	0xcb8 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x270>
     cbc:      	addi	a1, a1, 0x4
     cc0:      	lw	a2, 0x70(sp)
     cc4:      	beq	a0, a2, 0xcc4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x27c>
     cc8:      	mv	a2, a0
     ccc:      	addi	a0, a0, 0x1
     cd0:      	bgeu	a0, s8, 0xcd0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x288>
     cd4:      	slli	a2, a2, 0x2
     cd8:      	add	a2, s11, a2
     cdc:      	mv	a3, a1
     ce0:      	j	0xce0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x298>
     ce4:      	sw	a4, 0x0(a2)
     ce8:      	sw	a5, 0x0(a3)
     cec:      	addi	a3, a3, 0x4
     cf0:      	beq	a3, s4, 0xcf0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2a8>
     cf4:      	lw	a4, 0x0(a3)
     cf8:      	lw	a5, 0x0(a2)
     cfc:      	slli	a6, a4, 0x1
     d00:      	slli	a7, a5, 0x1
     d04:      	add	a6, s0, a6
     d08:      	add	a7, s0, a7
     d0c:      	lh	a6, 0x0(a6)
     d10:      	lh	a7, 0x0(a7)
     d14:      	blt	a7, a6, 0xd14 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2cc>
     d18:      	bgeu	a4, a5, 0xd18 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2d0>
     d1c:      	beq	a6, a7, 0xd1c <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2d4>
     d20:      	j	0xd20 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2d8>
     d24:      	lw	a0, 0x48(sp)
     d28:      	beqz	a0, 0xd28 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2e0>
     d2c:      	li	a0, 0x4
     d30:      	bltu	s8, a0, 0xd30 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2e8>
     d34:      	li	s8, 0x4
     d38:      	j	0xd38 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x2f0>
     d3c:      	addi	a0, sp, 0x78
     d40:      	li	a2, 0x40
     d44:      	li	a1, 0x0
     d48:      	auipc	ra, 0x0
     d4c:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x300>
     d50:      	j	0xd50 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x308>
     d54:      	addi	s11, sp, 0xfc
     d58:      	lw	s8, 0x58(sp)
     d5c:      	lw	s1, 0xc(sp)
     d60:      	addi	a0, sp, 0x78
     d64:      	li	a2, 0x40
     d68:      	li	a1, 0x0
     d6c:      	auipc	ra, 0x0
     d70:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x324>
     d74:      	beqz	s8, 0xd74 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x32c>
     d78:      	li	s7, 0x0
     d7c:      	li	s5, 0x0
     d80:      	li	s6, 0x0
     d84:      	lw	a0, 0x50(sp)
     d88:      	sub	s1, a0, s1
     d8c:      	lw	a0, 0x20(sp)
     d90:      	add	s1, a0, s1
     d94:      	sw	s8, 0x58(sp)
     d98:      	j	0xd98 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x350>
     d9c:      	add	s5, s11, s3
     da0:      	addi	s11, sp, 0xfc
     da4:      	lw	s8, 0x58(sp)
     da8:      	addi	s7, s7, 0x1
     dac:      	mv	s6, s4
     db0:      	beq	s7, s8, 0xdb0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x368>
     db4:      	slli	a0, s7, 0x2
     db8:      	lb	a1, 0x0(s1)
     dbc:      	lb	a2, 0x1(s1)
     dc0:      	lb	a3, 0x2(s1)
     dc4:      	lb	a4, 0x3(s1)
     dc8:      	lb	a5, 0x4(s1)
     dcc:      	lb	a6, 0x5(s1)
     dd0:      	lb	a7, 0x6(s1)
     dd4:      	lb	t0, 0x7(s1)
     dd8:      	add	a0, s11, a0
     ddc:      	lw	a0, 0x0(a0)
     de0:      	lb	t1, 0x8(s1)
     de4:      	lb	t2, 0x9(s1)
     de8:      	lb	t3, 0xa(s1)
     dec:      	lb	t4, 0xb(s1)
     df0:      	slli	t5, a0, 0x2
     df4:      	slli	a0, a0, 0x4
     df8:      	sub	s9, a0, t5
     dfc:      	lw	a0, 0x5c(sp)
     e00:      	add	s9, a0, s9
     e04:      	lb	a0, 0x0(s9)
     e08:      	lb	t5, 0x1(s9)
     e0c:      	lb	t6, 0x2(s9)
     e10:      	lb	s3, 0x3(s9)
     e14:      	mul	a0, a0, a1
     e18:      	mul	a1, t5, a2
     e1c:      	mul	a2, t6, a3
     e20:      	mul	a3, s3, a4
     e24:      	lb	a4, 0x4(s9)
     e28:      	lb	t5, 0x5(s9)
     e2c:      	lb	t6, 0x6(s9)
     e30:      	lb	s3, 0x7(s9)
     e34:      	mul	a4, a4, a5
     e38:      	mul	a5, t5, a6
     e3c:      	mul	a6, t6, a7
     e40:      	mul	a7, s3, t0
     e44:      	lb	t0, 0x8(s9)
     e48:      	lb	t5, 0x9(s9)
     e4c:      	lb	t6, 0xa(s9)
     e50:      	lb	s3, 0xb(s9)
     e54:      	mul	t0, t0, t1
     e58:      	mul	t1, t5, t2
     e5c:      	mul	t2, t6, t3
     e60:      	add	a0, a1, a0
     e64:      	add	a2, a3, a2
     e68:      	add	a4, a5, a4
     e6c:      	add	a7, t0, a7
     e70:      	add	a0, a2, a0
     e74:      	add	a4, a6, a4
     e78:      	add	a7, t1, a7
     e7c:      	add	a0, a4, a0
     e80:      	add	a7, t2, a7
     e84:      	add	a0, a7, a0
     e88:      	mul	a1, s3, t4
     e8c:      	add	a0, a1, a0
     e90:      	addi	a1, sp, 0x76
     e94:      	fmv.s	fa0, fs2
     e98:      	auipc	ra, 0x0
     e9c:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x450>
     ea0:      	bnez	a0, 0xea0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x458>
     ea4:      	lh	a0, 0x76(sp)
     ea8:      	beqz	s7, 0xea8 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x460>
     eac:      	mv	s4, s6
     eb0:      	blt	a0, s6, 0xeb0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x468>
     eb4:      	mv	s4, a0
     eb8:      	sub	a0, s6, s4
     ebc:      	lui	s3, 0xffff8
     ec0:      	blt	s3, a0, 0xec0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x478>
     ec4:      	lui	a0, 0xffff8
     ec8:      	auipc	ra, 0x0
     ecc:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x480>
     ed0:      	lh	a1, 0x76(sp)
     ed4:      	sub	a1, a1, s4
     ed8:      	srai	a2, a1, 0x1f
     edc:      	and	a1, a2, a1
     ee0:      	blt	s3, a1, 0xee0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x498>
     ee4:      	lui	a1, 0xffff8
     ee8:      	addi	a0, a0, 0x400
     eec:      	slli	a0, a0, 0x1
     ef0:      	lui	s3, 0x0
     ef4:      	mv	s3, s3
     ef8:      	add	a0, s3, a0
     efc:      	lhu	s8, 0x0(a0)
     f00:      	mv	a0, a1
     f04:      	auipc	ra, 0x0
     f08:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x4bc>
     f0c:      	addi	a0, a0, 0x400
     f10:      	slli	a0, a0, 0x1
     f14:      	add	a0, s3, a0
     f18:      	lhu	s3, 0x0(a0)
     f1c:      	mulh	s6, s8, s5
     f20:      	mul	a0, s8, s5
     f24:      	mv	a1, s6
     f28:      	auipc	ra, 0x0
     f2c:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x4e0>
     f30:      	slli	a2, a1, 0x11
     f34:      	srli	a3, a0, 0xf
     f38:      	slli	a1, a0, 0x1
     f3c:      	and	a1, a1, s10
     f40:      	or	s11, a3, a2
     f44:      	bltu	s2, a1, 0xf44 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x4fc>
     f48:      	and	a0, a0, s2
     f4c:      	beqz	a0, 0xf4c <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x504>
     f50:      	bne	a1, s2, 0xf50 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x508>
     f54:      	addi	s11, s11, 0x1
     f58:      	bgez	s6, 0xf58 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x510>
     f5c:      	neg	s11, s11
     f60:      	addi	s6, sp, 0x78
     f64:      	j	0xf64 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x51c>
     f68:      	lb	a0, 0x0(s9)
     f6c:      	mul	a0, a0, s3
     f70:      	srai	a3, a0, 0x1f
     f74:      	add	a0, a2, a0
     f78:      	sltu	a2, a0, a2
     f7c:      	add	a1, a1, a3
     f80:      	add	a1, a1, a2
     f84:      	sw	a0, 0x0(s6)
     f88:      	sw	a1, 0x4(s6)
     f8c:      	addi	s6, s6, 0x8
     f90:      	addi	s9, s9, 0x1
     f94:      	addi	a0, sp, 0xb8
     f98:      	beq	s6, a0, 0xf98 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x550>
     f9c:      	lw	a0, 0x4(s6)
     fa0:      	lw	a1, 0x0(s6)
     fa4:      	mul	s5, a0, s8
     fa8:      	mulhu	a0, a1, s8
     fac:      	add	s5, a0, s5
     fb0:      	mul	a0, a1, s8
     fb4:      	mv	a1, s5
     fb8:      	auipc	ra, 0x0
     fbc:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x570>
     fc0:      	slli	a2, a1, 0x11
     fc4:      	srli	a3, a0, 0xf
     fc8:      	or	a2, a3, a2
     fcc:      	slli	a3, a0, 0x1
     fd0:      	and	a3, a3, s10
     fd4:      	srli	a1, a1, 0xf
     fd8:      	bltu	s2, a3, 0xfd8 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x590>
     fdc:      	and	a0, a0, s2
     fe0:      	beqz	a0, 0xfe0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x598>
     fe4:      	bne	a3, s2, 0xfe4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x59c>
     fe8:      	addi	a2, a2, 0x1
     fec:      	seqz	a0, a2
     ff0:      	add	a1, a1, a0
     ff4:      	bgez	s5, 0xff4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x5ac>
     ff8:      	snez	a0, a2
     ffc:      	neg	a2, a2
    1000:      	neg	a1, a1
    1004:      	sub	a1, a1, a0
    1008:      	j	0x1008 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x5c0>
    100c:      	lb	a1, 0x0(s9)
    1010:      	lb	a2, 0x1(s9)
    1014:      	lb	a3, 0x2(s9)
    1018:      	lb	a4, 0x3(s9)
    101c:      	lb	a5, 0x4(s9)
    1020:      	lb	a6, 0x5(s9)
    1024:      	lb	a7, 0x6(s9)
    1028:      	lb	t0, 0x7(s9)
    102c:      	slli	t1, a1, 0xf
    1030:      	srai	a1, a1, 0x1f
    1034:      	slli	t2, a2, 0xf
    1038:      	srai	a2, a2, 0x1f
    103c:      	slli	t3, a3, 0xf
    1040:      	srai	a3, a3, 0x1f
    1044:      	slli	t4, a4, 0xf
    1048:      	srai	a4, a4, 0x1f
    104c:      	slli	t5, a5, 0xf
    1050:      	srai	a5, a5, 0x1f
    1054:      	sw	t1, 0x78(sp)
    1058:      	sw	a1, 0x7c(sp)
    105c:      	sw	t2, 0x80(sp)
    1060:      	sw	a2, 0x84(sp)
    1064:      	slli	a1, a6, 0xf
    1068:      	srai	a2, a6, 0x1f
    106c:      	sw	t3, 0x88(sp)
    1070:      	sw	a3, 0x8c(sp)
    1074:      	sw	t4, 0x90(sp)
    1078:      	sw	a4, 0x94(sp)
    107c:      	slli	a3, a7, 0xf
    1080:      	srai	a4, a7, 0x1f
    1084:      	sw	t5, 0x98(sp)
    1088:      	sw	a5, 0x9c(sp)
    108c:      	sw	a1, 0xa0(sp)
    1090:      	sw	a2, 0xa4(sp)
    1094:      	slli	a1, t0, 0xf
    1098:      	srai	a2, t0, 0x1f
    109c:      	sw	a3, 0xa8(sp)
    10a0:      	sw	a4, 0xac(sp)
    10a4:      	sw	a1, 0xb0(sp)
    10a8:      	sw	a2, 0xb4(sp)
    10ac:      	lui	s5, 0x8
    10b0:      	mv	s4, a0
    10b4:      	j	0x10b4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x66c>
    10b8:      	li	s5, 0x0
    10bc:      	lw	s3, 0x14(sp)
    10c0:      	lw	a0, 0x50(sp)
    10c4:      	add	s3, a0, s3
    10c8:      	addi	s1, sp, 0x78
    10cc:      	addi	s3, s3, 0x10
    10d0:      	srai	s6, s5, 0x1f
    10d4:      	lw	s4, 0x54(sp)
    10d8:      	j	0x10d8 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x690>
    10dc:      	fcvt.s.w	fa5, a0
    10e0:      	fmul.s	fa5, fa5, fs3
    10e4:      	fmul.s	fa5, fs0, fa5
    10e8:      	fmv.x.w	a0, fa5
    10ec:      	srli	a1, a0, 0x10
    10f0:      	slli	a2, a0, 0x10
    10f4:      	slli	a0, a0, 0xf
    10f8:      	srli	a2, a2, 0x10
    10fc:      	srli	a0, a0, 0xf
    1100:      	sltu	a2, s2, a2
    1104:      	lui	a3, 0x18
    1108:      	xor	a0, a0, a3
    110c:      	seqz	a0, a0
    1110:      	or	a0, a2, a0
    1114:      	add	a0, a1, a0
    1118:      	sh	a0, 0x0(s4)
    111c:      	addi	s4, s4, 0x2
    1120:      	addi	s1, s1, 0x8
    1124:      	beq	s4, s3, 0x1124 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x6dc>
    1128:      	lw	a0, 0x0(s1)
    112c:      	lw	s9, 0x4(s1)
    1130:      	srli	a1, a0, 0x10
    1134:      	slli	a2, s9, 0x10
    1138:      	or	a1, a2, a1
    113c:      	slli	a0, a0, 0x10
    1140:      	auipc	ra, 0x0
    1144:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x6f8>
    1148:      	mv	s7, a0
    114c:      	mv	s8, a1
    1150:      	mv	a2, s5
    1154:      	mv	a3, s6
    1158:      	auipc	ra, 0x0
    115c:      	jalr	ra <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x710>
    1160:      	mul	a2, a0, s6
    1164:      	mulhu	a3, a0, s5
    1168:      	mul	a1, a1, s5
    116c:      	mul	a4, a0, s5
    1170:      	add	a2, a3, a2
    1174:      	sltu	a3, s7, a4
    1178:      	sub	a1, s8, a1
    117c:      	sub	a4, s7, a4
    1180:      	sub	a1, a1, a2
    1184:      	sub	a1, a1, a3
    1188:      	slli	a1, a1, 0x1
    118c:      	srli	a2, a4, 0x1f
    1190:      	or	a1, a1, a2
    1194:      	slli	a2, a4, 0x1
    1198:      	beq	a1, s6, 0x1198 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x750>
    119c:      	sltu	a3, s6, a1
    11a0:      	beqz	a3, 0x11a0 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x758>
    11a4:      	j	0x11a4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x75c>
    11a8:      	sltu	a3, s5, a2
    11ac:      	bnez	a3, 0x11ac <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x764>
    11b0:      	andi	a3, a0, 0x1
    11b4:      	beqz	a3, 0x11b4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x76c>
    11b8:      	xor	a2, a2, s5
    11bc:      	xor	a1, a1, s6
    11c0:      	or	a1, a2, a1
    11c4:      	bnez	a1, 0x11c4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x77c>
    11c8:      	addi	a0, a0, 0x1
    11cc:      	bgez	s9, 0x11cc <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x784>
    11d0:      	neg	a0, a0
    11d4:      	j	0x11d4 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x78c>
    11d8:      	li	a0, 0x0
    11dc:      	lw	t0, 0x4c(sp)
    11e0:      	addi	t0, t0, 0x1
    11e4:      	lw	a1, 0x70(sp)
    11e8:      	addi	a1, a1, 0x1
    11ec:      	sw	a1, 0x70(sp)
    11f0:      	lw	a1, 0x54(sp)
    11f4:      	addi	a1, a1, 0x10
    11f8:      	sw	a1, 0x54(sp)
    11fc:      	lw	a6, 0x1c(sp)
    1200:      	lw	a2, 0x18(sp)
    1204:      	lw	a7, 0x10(sp)
    1208:      	bne	t0, a2, 0x1208 <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x7c0>
    120c:      	j	0x120c <_Z6attn_dPvjjjPKaS1_S1_S1_fffPt+0x7c4>
    1210:      	li	a0, -0x2
    1214:      	lw	ra, 0x1bc(sp)
    1218:      	lw	s0, 0x1b8(sp)
    121c:      	lw	s1, 0x1b4(sp)
    1220:      	lw	s2, 0x1b0(sp)
    1224:      	lw	s3, 0x1ac(sp)
    1228:      	lw	s4, 0x1a8(sp)
    122c:      	lw	s5, 0x1a4(sp)
    1230:      	lw	s6, 0x1a0(sp)
    1234:      	lw	s7, 0x19c(sp)
    1238:      	lw	s8, 0x198(sp)
    123c:      	lw	s9, 0x194(sp)
    1240:      	lw	s10, 0x190(sp)
    1244:      	lw	s11, 0x18c(sp)
    1248:      	flw	fs0, 0x188(sp)
    124c:      	flw	fs1, 0x184(sp)
    1250:      	flw	fs2, 0x180(sp)
    1254:      	flw	fs3, 0x17c(sp)
    1258:      	addi	sp, sp, 0x1c0
    125c:      	ret

