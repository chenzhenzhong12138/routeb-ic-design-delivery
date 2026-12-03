
tu_O2.o:	file format elf32-littleriscv

Disassembly of section .text:

00000000 <_Z8popcountl>:
       0:      	addi	sp, sp, -0x10
       4:      	sw	a0, 0xc(sp)
       8:      	lw	a0, 0xc(sp)
       c:      	sw	a0, 0x8(sp)
      10:      	lw	a0, 0x8(sp)
      14:      	srli	a1, a0, 0x1
      18:      	lui	a2, 0x55555
      1c:      	addi	a2, a2, 0x555
      20:      	and	a1, a1, a2
      24:      	sub	a0, a0, a1
      28:      	sw	a0, 0x8(sp)
      2c:      	lw	a0, 0x8(sp)
      30:      	lui	a1, 0x33333
      34:      	addi	a1, a1, 0x333
      38:      	and	a2, a0, a1
      3c:      	srli	a0, a0, 0x2
      40:      	and	a0, a0, a1
      44:      	add	a0, a2, a0
      48:      	sw	a0, 0x8(sp)
      4c:      	lw	a0, 0x8(sp)
      50:      	srli	a1, a0, 0x4
      54:      	add	a0, a0, a1
      58:      	lui	a1, 0xf0f1
      5c:      	addi	a1, a1, -0xf1
      60:      	and	a0, a0, a1
      64:      	sw	a0, 0x8(sp)
      68:      	lw	a0, 0x8(sp)
      6c:      	srli	a1, a0, 0x8
      70:      	add	a0, a0, a1
      74:      	sw	a0, 0x8(sp)
      78:      	lw	a0, 0x8(sp)
      7c:      	srli	a1, a0, 0x10
      80:      	add	a0, a0, a1
      84:      	sw	a0, 0x8(sp)
      88:      	lw	a0, 0x8(sp)
      8c:      	andi	a0, a0, 0x3f
      90:      	addi	sp, sp, 0x10
      94:      	ret

00000098 <_Z24course_gpu_bf16_rne_bitsf>:
      98:      	fmv.x.w	a0, fa0
      9c:      	lui	a1, 0x10
      a0:      	lui	a2, 0x8
      a4:      	lui	a3, 0x18
      a8:      	addi	a1, a1, -0x1
      ac:      	and	a4, a0, a1
      b0:      	sltu	a2, a2, a4
      b4:      	srli	a4, a0, 0x10
      b8:      	slli	a0, a0, 0xf
      bc:      	srli	a0, a0, 0xf
      c0:      	xor	a0, a0, a3
      c4:      	seqz	a0, a0
      c8:      	or	a0, a2, a0
      cc:      	add	a0, a4, a0
      d0:      	and	a0, a0, a1
      d4:      	ret

000000d8 <_ZL14gpu_float_bitsf>:
      d8:      	fmv.x.w	a0, fa0
      dc:      	ret

000000e0 <_Z22course_gpu_exp_neg_q15i>:
      e0:      	srai	a1, a0, 0x1f
      e4:      	and	a0, a1, a0
      e8:      	lui	a1, 0xffff8
      ec:      	blt	a1, a0, 0xec <_Z22course_gpu_exp_neg_q15i+0xc>
      f0:      	lui	a0, 0xffff8
      f4:      	addi	sp, sp, -0x10
      f8:      	sw	ra, 0xc(sp)
      fc:      	auipc	ra, 0x0
     100:      	jalr	ra <_Z22course_gpu_exp_neg_q15i+0x1c>
     104:      	addi	a0, a0, 0x400
     108:      	slli	a0, a0, 0x1
     10c:      	lui	a1, 0x0
     110:      	mv	a1, a1
     114:      	add	a0, a1, a0
     118:      	lhu	a0, 0x0(a0)
     11c:      	lw	ra, 0xc(sp)
     120:      	addi	sp, sp, 0x10
     124:      	ret

00000128 <_ZL19gpu_round_q11_to_q6i>:
     128:      	addi	sp, sp, -0x20
     12c:      	sw	ra, 0x1c(sp)
     130:      	sw	a0, 0x18(sp)
     134:      	lw	a0, 0x18(sp)
     138:      	auipc	ra, 0x0
     13c:      	jalr	ra <_ZL19gpu_round_q11_to_q6i+0x10>
     140:      	sw	a0, 0x14(sp)
     144:      	lw	a0, 0x14(sp)
     148:      	srli	a0, a0, 0x5
     14c:      	sw	a0, 0x10(sp)
     150:      	lw	a0, 0x14(sp)
     154:      	andi	a0, a0, 0x1f
     158:      	sw	a0, 0xc(sp)
     15c:      	lw	a0, 0xc(sp)
     160:      	li	a1, 0x10
     164:      	bltu	a1, a0, 0x164 <_ZL19gpu_round_q11_to_q6i+0x3c>
     168:      	j	0x168 <_ZL19gpu_round_q11_to_q6i+0x40>
     16c:      	lw	a0, 0xc(sp)
     170:      	li	a1, 0x10
     174:      	bne	a0, a1, 0x174 <_ZL19gpu_round_q11_to_q6i+0x4c>
     178:      	j	0x178 <_ZL19gpu_round_q11_to_q6i+0x50>
     17c:      	lbu	a0, 0x10(sp)
     180:      	andi	a0, a0, 0x1
     184:      	beqz	a0, 0x184 <_ZL19gpu_round_q11_to_q6i+0x5c>
     188:      	j	0x188 <_ZL19gpu_round_q11_to_q6i+0x60>
     18c:      	lw	a0, 0x10(sp)
     190:      	addi	a0, a0, 0x1
     194:      	sw	a0, 0x10(sp)
     198:      	j	0x198 <_ZL19gpu_round_q11_to_q6i+0x70>
     19c:      	lw	a0, 0x18(sp)
     1a0:      	bgez	a0, 0x1a0 <_ZL19gpu_round_q11_to_q6i+0x78>
     1a4:      	j	0x1a4 <_ZL19gpu_round_q11_to_q6i+0x7c>
     1a8:      	lw	a0, 0x10(sp)
     1ac:      	neg	a0, a0
     1b0:      	j	0x1b0 <_ZL19gpu_round_q11_to_q6i+0x88>
     1b4:      	lw	a0, 0x10(sp)
     1b8:      	j	0x1b8 <_ZL19gpu_round_q11_to_q6i+0x90>
     1bc:      	lw	ra, 0x1c(sp)
     1c0:      	addi	sp, sp, 0x20
     1c4:      	ret

000001c8 <_Z19course_gpu_silu_q11i>:
     1c8:      	lui	a1, 0x8
     1cc:      	addi	a1, a1, -0x1
     1d0:      	blt	a0, a1, 0x1d0 <_Z19course_gpu_silu_q11i+0x8>
     1d4:      	mv	a0, a1
     1d8:      	lui	a1, 0xffff8
     1dc:      	blt	a1, a0, 0x1dc <_Z19course_gpu_silu_q11i+0x14>
     1e0:      	lui	a0, 0xffff8
     1e4:      	addi	sp, sp, -0x10
     1e8:      	sw	ra, 0xc(sp)
     1ec:      	auipc	ra, 0x0
     1f0:      	jalr	ra <_Z19course_gpu_silu_q11i+0x24>
     1f4:      	li	a1, 0x400
     1f8:      	lw	ra, 0xc(sp)
     1fc:      	addi	sp, sp, 0x10
     200:      	blt	a0, a1, 0x200 <_Z19course_gpu_silu_q11i+0x38>
     204:      	li	a0, 0x400
     208:      	addi	a1, a0, 0x400
     20c:      	slti	a0, a0, -0x3ff
     210:      	addi	a0, a0, -0x1
     214:      	and	a0, a0, a1
     218:      	slli	a0, a0, 0x1
     21c:      	lui	a1, 0x0
     220:      	mv	a1, a1
     224:      	add	a0, a1, a0
     228:      	lh	a0, 0x0(a0)
     22c:      	ret

00000230 <_Z31course_gpu_int32_scale_to_q5_11ifPs>:
     230:      	addi	sp, sp, -0x50
     234:      	sw	ra, 0x4c(sp)
     238:      	sw	a0, 0x44(sp)
     23c:      	fsw	fa0, 0x40(sp)
     240:      	sw	a1, 0x3c(sp)
     244:      	lw	a0, 0x3c(sp)
     248:      	bnez	a0, 0x248 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x18>
     24c:      	j	0x24c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1c>
     250:      	li	a0, -0x1
     254:      	sw	a0, 0x48(sp)
     258:      	j	0x258 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x28>
     25c:      	flw	fa0, 0x40(sp)
     260:      	auipc	ra, 0x0
     264:      	jalr	ra <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x30>
     268:      	sw	a0, 0x38(sp)
     26c:      	lw	a0, 0x38(sp)
     270:      	lui	a1, 0x7f800
     274:      	and	a0, a0, a1
     278:      	beq	a0, a1, 0x278 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x48>
     27c:      	j	0x27c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x4c>
     280:      	lw	a0, 0x38(sp)
     284:      	slli	a0, a0, 0x1
     288:      	beqz	a0, 0x288 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x58>
     28c:      	j	0x28c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x5c>
     290:      	flw	fa5, 0x40(sp)
     294:      	lui	a0, 0x37800
     298:      	fmv.w.x	fa4, a0
     29c:      	flt.s	a0, fa5, fa4
     2a0:      	bnez	a0, 0x2a0 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x70>
     2a4:      	j	0x2a4 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x74>
     2a8:      	flw	fa5, 0x40(sp)
     2ac:      	lui	a0, 0x47800
     2b0:      	fmv.w.x	fa4, a0
     2b4:      	flt.s	a0, fa4, fa5
     2b8:      	beqz	a0, 0x2b8 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x88>
     2bc:      	j	0x2bc <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x8c>
     2c0:      	li	a0, -0x2
     2c4:      	sw	a0, 0x48(sp)
     2c8:      	li	a0, 0x1
     2cc:      	sw	a0, 0x34(sp)
     2d0:      	j	0x2d0 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0xa0>
     2d4:      	lw	a0, 0x38(sp)
     2d8:      	slli	a0, a0, 0x1
     2dc:      	srli	a0, a0, 0x18
     2e0:      	sw	a0, 0x30(sp)
     2e4:      	lw	a0, 0x38(sp)
     2e8:      	slli	a0, a0, 0x9
     2ec:      	srli	a0, a0, 0x9
     2f0:      	lui	a1, 0x800
     2f4:      	or	a0, a0, a1
     2f8:      	sw	zero, 0x2c(sp)
     2fc:      	sw	a0, 0x28(sp)
     300:      	lw	a0, 0x44(sp)
     304:      	srai	a1, a0, 0x1f
     308:      	auipc	ra, 0x0
     30c:      	jalr	ra <_Z31course_gpu_int32_scale_to_q5_11ifPs+0xd8>
     310:      	sw	a1, 0x24(sp)
     314:      	sw	a0, 0x20(sp)
     318:      	lw	a0, 0x24(sp)
     31c:      	lw	a1, 0x20(sp)
     320:      	lw	a2, 0x28(sp)
     324:      	lw	a3, 0x2c(sp)
     328:      	mul	a3, a1, a3
     32c:      	mulhu	a4, a1, a2
     330:      	add	a3, a4, a3
     334:      	mul	a0, a0, a2
     338:      	add	a0, a3, a0
     33c:      	mul	a1, a1, a2
     340:      	sw	a1, 0x18(sp)
     344:      	sw	a0, 0x1c(sp)
     348:      	lw	a0, 0x30(sp)
     34c:      	addi	a0, a0, -0x8b
     350:      	sw	a0, 0x14(sp)
     354:      	lw	a0, 0x14(sp)
     358:      	bltz	a0, 0x358 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x128>
     35c:      	j	0x35c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x12c>
     360:      	lw	a0, 0x18(sp)
     364:      	lw	a1, 0x1c(sp)
     368:      	lw	a2, 0x14(sp)
     36c:      	sll	a1, a1, a2
     370:      	not	a3, a2
     374:      	srli	a4, a0, 0x1
     378:      	srl	a3, a4, a3
     37c:      	or	a1, a1, a3
     380:      	sll	a0, a0, a2
     384:      	addi	a2, a2, -0x20
     388:      	bltz	a2, 0x388 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x158>
     38c:      	mv	a1, a0
     390:      	srai	a2, a2, 0x1f
     394:      	and	a0, a2, a0
     398:      	j	0x398 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x168>
     39c:      	lw	a1, 0x1c(sp)
     3a0:      	lw	a0, 0x18(sp)
     3a4:      	lw	a3, 0x14(sp)
     3a8:      	neg	a2, a3
     3ac:      	li	a4, -0x20
     3b0:      	sub	a4, a4, a3
     3b4:      	slti	a4, a4, 0x0
     3b8:      	neg	a5, a4
     3bc:      	li	a6, 0x1
     3c0:      	sll	a2, a6, a2
     3c4:      	and	a2, a5, a2
     3c8:      	neg	a3, a3
     3cc:      	sll	a3, a6, a3
     3d0:      	addi	a4, a4, -0x1
     3d4:      	and	a3, a4, a3
     3d8:      	auipc	ra, 0x0
     3dc:      	jalr	ra <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1a8>
     3e0:      	j	0x3e0 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1b0>
     3e4:      	sw	a0, 0x8(sp)
     3e8:      	sw	a1, 0xc(sp)
     3ec:      	lw	a0, 0x44(sp)
     3f0:      	bgez	a0, 0x3f0 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1c0>
     3f4:      	j	0x3f4 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1c4>
     3f8:      	lw	a0, 0xc(sp)
     3fc:      	lw	a1, 0x8(sp)
     400:      	srli	a1, a1, 0xf
     404:      	or	a0, a0, a1
     408:      	beqz	a0, 0x408 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1d8>
     40c:      	j	0x40c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1dc>
     410:      	lui	a0, 0xffff8
     414:      	j	0x414 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1e4>
     418:      	lw	a0, 0x8(sp)
     41c:      	neg	a0, a0
     420:      	slli	a0, a0, 0x10
     424:      	srai	a0, a0, 0x10
     428:      	j	0x428 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x1f8>
     42c:      	lw	a1, 0x3c(sp)
     430:      	sh	a0, 0x0(a1)
     434:      	j	0x434 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x204>
     438:      	lw	a0, 0x8(sp)
     43c:      	lw	a1, 0xc(sp)
     440:      	lui	a2, 0x8
     444:      	addi	a2, a2, -0x1
     448:      	sltu	a0, a0, a2
     44c:      	seqz	a1, a1
     450:      	and	a0, a1, a0
     454:      	bnez	a0, 0x454 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x224>
     458:      	j	0x458 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x228>
     45c:      	lui	a0, 0x8
     460:      	addi	a0, a0, -0x1
     464:      	j	0x464 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x234>
     468:      	lh	a0, 0x8(sp)
     46c:      	j	0x46c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x23c>
     470:      	lw	a1, 0x3c(sp)
     474:      	sh	a0, 0x0(a1)
     478:      	j	0x478 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x248>
     47c:      	sw	zero, 0x48(sp)
     480:      	li	a0, 0x1
     484:      	sw	a0, 0x34(sp)
     488:      	j	0x488 <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x258>
     48c:      	j	0x48c <_Z31course_gpu_int32_scale_to_q5_11ifPs+0x25c>
     490:      	lw	a0, 0x48(sp)
     494:      	lw	ra, 0x4c(sp)
     498:      	addi	sp, sp, 0x50
     49c:      	ret

000004a0 <_ZL24gpu_signed_magnitude_i64x>:
     4a0:      	addi	sp, sp, -0x20
     4a4:      	sw	a1, 0x1c(sp)
     4a8:      	sw	a0, 0x18(sp)
     4ac:      	lw	a0, 0x18(sp)
     4b0:      	lw	a1, 0x1c(sp)
     4b4:      	sw	a1, 0x14(sp)
     4b8:      	sw	a0, 0x10(sp)
     4bc:      	lw	a0, 0x14(sp)
     4c0:      	srai	a0, a0, 0x1f
     4c4:      	sw	a0, 0xc(sp)
     4c8:      	sw	a0, 0x8(sp)
     4cc:      	lw	a0, 0x10(sp)
     4d0:      	lw	a1, 0x14(sp)
     4d4:      	lw	a2, 0x8(sp)
     4d8:      	lw	a3, 0xc(sp)
     4dc:      	xor	a1, a1, a3
     4e0:      	xor	a0, a0, a2
     4e4:      	sltu	a4, a0, a2
     4e8:      	sub	a1, a1, a3
     4ec:      	sub	a1, a1, a4
     4f0:      	sub	a0, a0, a2
     4f4:      	addi	sp, sp, 0x20
     4f8:      	ret

000004fc <_ZL18gpu_round_even_u64yy>:
     4fc:      	addi	sp, sp, -0x40
     500:      	sw	ra, 0x3c(sp)
     504:      	sw	a1, 0x34(sp)
     508:      	sw	a0, 0x30(sp)
     50c:      	sw	a3, 0x2c(sp)
     510:      	sw	a2, 0x28(sp)
     514:      	lw	a0, 0x2c(sp)
     518:      	lw	a1, 0x28(sp)
     51c:      	or	a0, a1, a0
     520:      	beqz	a0, 0x520 <_ZL18gpu_round_even_u64yy+0x24>
     524:      	j	0x524 <_ZL18gpu_round_even_u64yy+0x28>
     528:      	lw	a0, 0x2c(sp)
     52c:      	lw	a1, 0x28(sp)
     530:      	seqz	a2, a1
     534:      	sub	a2, a0, a2
     538:      	addi	a3, a1, -0x1
     53c:      	and	a1, a1, a3
     540:      	and	a0, a0, a2
     544:      	or	a0, a1, a0
     548:      	bnez	a0, 0x548 <_ZL18gpu_round_even_u64yy+0x4c>
     54c:      	j	0x54c <_ZL18gpu_round_even_u64yy+0x50>
     550:      	sw	zero, 0x14(sp)
     554:      	lw	a0, 0x28(sp)
     558:      	lw	a1, 0x2c(sp)
     55c:      	sw	a1, 0xc(sp)
     560:      	sw	a0, 0x8(sp)
     564:      	j	0x564 <_ZL18gpu_round_even_u64yy+0x68>
     568:      	lw	a0, 0x8(sp)
     56c:      	lw	a1, 0xc(sp)
     570:      	seqz	a1, a1
     574:      	sltiu	a0, a0, 0x2
     578:      	and	a0, a1, a0
     57c:      	beqz	a0, 0x57c <_ZL18gpu_round_even_u64yy+0x80>
     580:      	j	0x580 <_ZL18gpu_round_even_u64yy+0x84>
     584:      	j	0x584 <_ZL18gpu_round_even_u64yy+0x88>
     588:      	lw	a0, 0x14(sp)
     58c:      	addi	a0, a0, 0x1
     590:      	sw	a0, 0x14(sp)
     594:      	j	0x594 <_ZL18gpu_round_even_u64yy+0x98>
     598:      	lw	a0, 0x8(sp)
     59c:      	lw	a1, 0xc(sp)
     5a0:      	slli	a2, a1, 0x1f
     5a4:      	srli	a0, a0, 0x1
     5a8:      	or	a0, a0, a2
     5ac:      	srli	a1, a1, 0x1
     5b0:      	sw	a1, 0xc(sp)
     5b4:      	sw	a0, 0x8(sp)
     5b8:      	j	0x5b8 <_ZL18gpu_round_even_u64yy+0xbc>
     5bc:      	lw	a1, 0x34(sp)
     5c0:      	lw	a0, 0x30(sp)
     5c4:      	lw	a2, 0x14(sp)
     5c8:      	srl	a0, a0, a2
     5cc:      	not	a3, a2
     5d0:      	slli	a4, a1, 0x1
     5d4:      	sll	a3, a4, a3
     5d8:      	or	a0, a0, a3
     5dc:      	srl	a1, a1, a2
     5e0:      	addi	a2, a2, -0x20
     5e4:      	bltz	a2, 0x5e4 <_ZL18gpu_round_even_u64yy+0xe8>
     5e8:      	mv	a0, a1
     5ec:      	srai	a2, a2, 0x1f
     5f0:      	and	a1, a2, a1
     5f4:      	sw	a1, 0x24(sp)
     5f8:      	sw	a0, 0x20(sp)
     5fc:      	lw	a0, 0x30(sp)
     600:      	lw	a1, 0x34(sp)
     604:      	lw	a2, 0x2c(sp)
     608:      	lw	a3, 0x28(sp)
     60c:      	seqz	a4, a3
     610:      	sub	a2, a2, a4
     614:      	addi	a3, a3, -0x1
     618:      	and	a1, a1, a2
     61c:      	and	a0, a0, a3
     620:      	sw	a0, 0x18(sp)
     624:      	sw	a1, 0x1c(sp)
     628:      	j	0x628 <_ZL18gpu_round_even_u64yy+0x12c>
     62c:      	lw	a0, 0x30(sp)
     630:      	lw	a1, 0x34(sp)
     634:      	lw	a2, 0x28(sp)
     638:      	lw	a3, 0x2c(sp)
     63c:      	auipc	ra, 0x0
     640:      	jalr	ra <_ZL18gpu_round_even_u64yy+0x140>
     644:      	sw	a1, 0x24(sp)
     648:      	sw	a0, 0x20(sp)
     64c:      	lw	a0, 0x30(sp)
     650:      	lw	a1, 0x34(sp)
     654:      	lw	a2, 0x28(sp)
     658:      	lw	a3, 0x2c(sp)
     65c:      	auipc	ra, 0x0
     660:      	jalr	ra <_ZL18gpu_round_even_u64yy+0x160>
     664:      	sw	a1, 0x1c(sp)
     668:      	sw	a0, 0x18(sp)
     66c:      	j	0x66c <_ZL18gpu_round_even_u64yy+0x170>
     670:      	lw	a0, 0x28(sp)
     674:      	lw	a1, 0x2c(sp)
     678:      	slli	a2, a1, 0x1f
     67c:      	srli	a0, a0, 0x1
     680:      	or	a0, a0, a2
     684:      	srli	a1, a1, 0x1
     688:      	sw	a1, 0x4(sp)
     68c:      	sw	a0, 0x0(sp)
     690:      	lw	a0, 0x18(sp)
     694:      	lw	a2, 0x1c(sp)
     698:      	lw	a3, 0x0(sp)
     69c:      	lw	a4, 0x4(sp)
     6a0:      	sltu	a1, a4, a2
     6a4:      	sltu	a0, a3, a0
     6a8:      	beq	a2, a4, 0x6a8 <_ZL18gpu_round_even_u64yy+0x1ac>
     6ac:      	mv	a0, a1
     6b0:      	bnez	a0, 0x6b0 <_ZL18gpu_round_even_u64yy+0x1b4>
     6b4:      	j	0x6b4 <_ZL18gpu_round_even_u64yy+0x1b8>
     6b8:      	lw	a0, 0x18(sp)
     6bc:      	lw	a1, 0x1c(sp)
     6c0:      	lw	a2, 0x0(sp)
     6c4:      	lw	a3, 0x4(sp)
     6c8:      	xor	a1, a1, a3
     6cc:      	xor	a0, a0, a2
     6d0:      	or	a0, a0, a1
     6d4:      	bnez	a0, 0x6d4 <_ZL18gpu_round_even_u64yy+0x1d8>
     6d8:      	j	0x6d8 <_ZL18gpu_round_even_u64yy+0x1dc>
     6dc:      	lbu	a0, 0x28(sp)
     6e0:      	andi	a0, a0, 0x1
     6e4:      	bnez	a0, 0x6e4 <_ZL18gpu_round_even_u64yy+0x1e8>
     6e8:      	j	0x6e8 <_ZL18gpu_round_even_u64yy+0x1ec>
     6ec:      	lbu	a0, 0x20(sp)
     6f0:      	andi	a0, a0, 0x1
     6f4:      	beqz	a0, 0x6f4 <_ZL18gpu_round_even_u64yy+0x1f8>
     6f8:      	j	0x6f8 <_ZL18gpu_round_even_u64yy+0x1fc>
     6fc:      	lw	a0, 0x24(sp)
     700:      	lw	a1, 0x20(sp)
     704:      	addi	a1, a1, 0x1
     708:      	seqz	a2, a1
     70c:      	add	a0, a0, a2
     710:      	sw	a1, 0x20(sp)
     714:      	sw	a0, 0x24(sp)
     718:      	j	0x718 <_ZL18gpu_round_even_u64yy+0x21c>
     71c:      	lw	a0, 0x20(sp)
     720:      	lw	a1, 0x24(sp)
     724:      	lw	ra, 0x3c(sp)
     728:      	addi	sp, sp, 0x40
     72c:      	ret

00000730 <_Z30course_gpu_q22_requantize_int8xfPa>:
     730:      	addi	sp, sp, -0x50
     734:      	sw	ra, 0x4c(sp)
     738:      	sw	a1, 0x44(sp)
     73c:      	sw	a0, 0x40(sp)
     740:      	fsw	fa0, 0x3c(sp)
     744:      	sw	a2, 0x38(sp)
     748:      	lw	a0, 0x38(sp)
     74c:      	bnez	a0, 0x74c <_Z30course_gpu_q22_requantize_int8xfPa+0x1c>
     750:      	j	0x750 <_Z30course_gpu_q22_requantize_int8xfPa+0x20>
     754:      	li	a0, -0x1
     758:      	sw	a0, 0x48(sp)
     75c:      	j	0x75c <_Z30course_gpu_q22_requantize_int8xfPa+0x2c>
     760:      	flw	fa0, 0x3c(sp)
     764:      	auipc	ra, 0x0
     768:      	jalr	ra <_Z30course_gpu_q22_requantize_int8xfPa+0x34>
     76c:      	sw	a0, 0x34(sp)
     770:      	lw	a0, 0x34(sp)
     774:      	lui	a1, 0x7f800
     778:      	and	a0, a0, a1
     77c:      	beq	a0, a1, 0x77c <_Z30course_gpu_q22_requantize_int8xfPa+0x4c>
     780:      	j	0x780 <_Z30course_gpu_q22_requantize_int8xfPa+0x50>
     784:      	lw	a0, 0x34(sp)
     788:      	slli	a0, a0, 0x1
     78c:      	beqz	a0, 0x78c <_Z30course_gpu_q22_requantize_int8xfPa+0x5c>
     790:      	j	0x790 <_Z30course_gpu_q22_requantize_int8xfPa+0x60>
     794:      	flw	fa5, 0x3c(sp)
     798:      	lui	a0, 0x37800
     79c:      	fmv.w.x	fa4, a0
     7a0:      	flt.s	a0, fa5, fa4
     7a4:      	bnez	a0, 0x7a4 <_Z30course_gpu_q22_requantize_int8xfPa+0x74>
     7a8:      	j	0x7a8 <_Z30course_gpu_q22_requantize_int8xfPa+0x78>
     7ac:      	flw	fa5, 0x3c(sp)
     7b0:      	lui	a0, 0x47800
     7b4:      	fmv.w.x	fa4, a0
     7b8:      	flt.s	a0, fa4, fa5
     7bc:      	beqz	a0, 0x7bc <_Z30course_gpu_q22_requantize_int8xfPa+0x8c>
     7c0:      	j	0x7c0 <_Z30course_gpu_q22_requantize_int8xfPa+0x90>
     7c4:      	li	a0, -0x2
     7c8:      	sw	a0, 0x48(sp)
     7cc:      	li	a0, 0x1
     7d0:      	sw	a0, 0x30(sp)
     7d4:      	j	0x7d4 <_Z30course_gpu_q22_requantize_int8xfPa+0xa4>
     7d8:      	lw	a0, 0x44(sp)
     7dc:      	lui	a1, 0xffff8
     7e0:      	blt	a0, a1, 0x7e0 <_Z30course_gpu_q22_requantize_int8xfPa+0xb0>
     7e4:      	j	0x7e4 <_Z30course_gpu_q22_requantize_int8xfPa+0xb4>
     7e8:      	lw	a0, 0x44(sp)
     7ec:      	lui	a1, 0x8
     7f0:      	blt	a0, a1, 0x7f0 <_Z30course_gpu_q22_requantize_int8xfPa+0xc0>
     7f4:      	j	0x7f4 <_Z30course_gpu_q22_requantize_int8xfPa+0xc4>
     7f8:      	li	a0, -0x3
     7fc:      	sw	a0, 0x48(sp)
     800:      	li	a0, 0x1
     804:      	sw	a0, 0x30(sp)
     808:      	j	0x808 <_Z30course_gpu_q22_requantize_int8xfPa+0xd8>
     80c:      	lw	a0, 0x34(sp)
     810:      	slli	a0, a0, 0x1
     814:      	srli	a0, a0, 0x18
     818:      	sw	a0, 0x2c(sp)
     81c:      	lw	a0, 0x34(sp)
     820:      	slli	a0, a0, 0x9
     824:      	srli	a0, a0, 0x9
     828:      	lui	a1, 0x800
     82c:      	or	a0, a0, a1
     830:      	sw	zero, 0x24(sp)
     834:      	sw	a0, 0x20(sp)
     838:      	lw	a1, 0x44(sp)
     83c:      	lw	a0, 0x40(sp)
     840:      	auipc	ra, 0x0
     844:      	jalr	ra <_Z30course_gpu_q22_requantize_int8xfPa+0x110>
     848:      	sw	a1, 0x1c(sp)
     84c:      	sw	a0, 0x18(sp)
     850:      	lw	a0, 0x2c(sp)
     854:      	li	a1, 0x80
     858:      	sub	a1, a1, a0
     85c:      	sw	a1, 0x14(sp)
     860:      	lw	a0, 0x14(sp)
     864:      	bltz	a0, 0x864 <_Z30course_gpu_q22_requantize_int8xfPa+0x134>
     868:      	j	0x868 <_Z30course_gpu_q22_requantize_int8xfPa+0x138>
     86c:      	lw	a0, 0x1c(sp)
     870:      	lw	a1, 0x18(sp)
     874:      	lw	a4, 0x14(sp)
     878:      	li	a2, -0x1
     87c:      	srl	a2, a2, a4
     880:      	not	a3, a4
     884:      	li	a5, -0x2
     888:      	sll	a3, a5, a3
     88c:      	or	a3, a2, a3
     890:      	addi	a4, a4, -0x20
     894:      	bltz	a4, 0x894 <_Z30course_gpu_q22_requantize_int8xfPa+0x164>
     898:      	mv	a3, a2
     89c:      	srai	a4, a4, 0x1f
     8a0:      	and	a4, a4, a2
     8a4:      	sltu	a1, a3, a1
     8a8:      	sltu	a2, a4, a0
     8ac:      	beq	a0, a4, 0x8ac <_Z30course_gpu_q22_requantize_int8xfPa+0x17c>
     8b0:      	mv	a1, a2
     8b4:      	beqz	a1, 0x8b4 <_Z30course_gpu_q22_requantize_int8xfPa+0x184>
     8b8:      	j	0x8b8 <_Z30course_gpu_q22_requantize_int8xfPa+0x188>
     8bc:      	lw	a0, 0x44(sp)
     8c0:      	srai	a0, a0, 0x1f
     8c4:      	xori	a0, a0, 0x7f
     8c8:      	lw	a1, 0x38(sp)
     8cc:      	sb	a0, 0x0(a1)
     8d0:      	sw	zero, 0x48(sp)
     8d4:      	li	a0, 0x1
     8d8:      	sw	a0, 0x30(sp)
     8dc:      	j	0x8dc <_Z30course_gpu_q22_requantize_int8xfPa+0x1ac>
     8e0:      	lw	a1, 0x18(sp)
     8e4:      	lw	a0, 0x1c(sp)
     8e8:      	lw	a2, 0x14(sp)
     8ec:      	sll	a0, a0, a2
     8f0:      	not	a3, a2
     8f4:      	srli	a4, a1, 0x1
     8f8:      	srl	a3, a4, a3
     8fc:      	or	a0, a0, a3
     900:      	sll	a1, a1, a2
     904:      	addi	a2, a2, -0x20
     908:      	bltz	a2, 0x908 <_Z30course_gpu_q22_requantize_int8xfPa+0x1d8>
     90c:      	mv	a0, a1
     910:      	srai	a2, a2, 0x1f
     914:      	and	a1, a2, a1
     918:      	sw	a1, 0x8(sp)
     91c:      	sw	a0, 0xc(sp)
     920:      	j	0x920 <_Z30course_gpu_q22_requantize_int8xfPa+0x1f0>
     924:      	lw	a2, 0x18(sp)
     928:      	lw	a0, 0x1c(sp)
     92c:      	lw	a4, 0x14(sp)
     930:      	neg	a1, a4
     934:      	addi	a3, a4, 0x1f
     938:      	slli	a5, a0, 0x1
     93c:      	sll	a3, a5, a3
     940:      	srl	a2, a2, a1
     944:      	or	a2, a2, a3
     948:      	li	a3, -0x20
     94c:      	sub	a3, a3, a4
     950:      	neg	a4, a4
     954:      	srl	a4, a0, a4
     958:      	bltz	a3, 0x958 <_Z30course_gpu_q22_requantize_int8xfPa+0x228>
     95c:      	mv	a2, a4
     960:      	srai	a3, a3, 0x1f
     964:      	srl	a0, a0, a1
     968:      	and	a0, a3, a0
     96c:      	sw	a0, 0xc(sp)
     970:      	sw	a2, 0x8(sp)
     974:      	j	0x974 <_Z30course_gpu_q22_requantize_int8xfPa+0x244>
     978:      	lw	a1, 0xc(sp)
     97c:      	lw	a0, 0x8(sp)
     980:      	lw	a3, 0x24(sp)
     984:      	lw	a2, 0x20(sp)
     988:      	auipc	ra, 0x0
     98c:      	jalr	ra <_Z30course_gpu_q22_requantize_int8xfPa+0x258>
     990:      	sw	a1, 0x4(sp)
     994:      	sw	a0, 0x0(sp)
     998:      	lw	a0, 0x44(sp)
     99c:      	bgez	a0, 0x99c <_Z30course_gpu_q22_requantize_int8xfPa+0x26c>
     9a0:      	j	0x9a0 <_Z30course_gpu_q22_requantize_int8xfPa+0x270>
     9a4:      	lw	a0, 0x0(sp)
     9a8:      	lw	a1, 0x4(sp)
     9ac:      	seqz	a1, a1
     9b0:      	sltiu	a0, a0, 0x80
     9b4:      	and	a0, a1, a0
     9b8:      	bnez	a0, 0x9b8 <_Z30course_gpu_q22_requantize_int8xfPa+0x288>
     9bc:      	j	0x9bc <_Z30course_gpu_q22_requantize_int8xfPa+0x28c>
     9c0:      	li	a0, -0x80
     9c4:      	j	0x9c4 <_Z30course_gpu_q22_requantize_int8xfPa+0x294>
     9c8:      	lw	a0, 0x0(sp)
     9cc:      	neg	a0, a0
     9d0:      	slli	a0, a0, 0x18
     9d4:      	srai	a0, a0, 0x18
     9d8:      	j	0x9d8 <_Z30course_gpu_q22_requantize_int8xfPa+0x2a8>
     9dc:      	lw	a1, 0x38(sp)
     9e0:      	sb	a0, 0x0(a1)
     9e4:      	j	0x9e4 <_Z30course_gpu_q22_requantize_int8xfPa+0x2b4>
     9e8:      	lw	a0, 0x0(sp)
     9ec:      	lw	a1, 0x4(sp)
     9f0:      	seqz	a1, a1
     9f4:      	sltiu	a0, a0, 0x7f
     9f8:      	and	a0, a1, a0
     9fc:      	bnez	a0, 0x9fc <_Z30course_gpu_q22_requantize_int8xfPa+0x2cc>
     a00:      	j	0xa00 <_Z30course_gpu_q22_requantize_int8xfPa+0x2d0>
     a04:      	li	a0, 0x7f
     a08:      	j	0xa08 <_Z30course_gpu_q22_requantize_int8xfPa+0x2d8>
     a0c:      	lb	a0, 0x0(sp)
     a10:      	j	0xa10 <_Z30course_gpu_q22_requantize_int8xfPa+0x2e0>
     a14:      	lw	a1, 0x38(sp)
     a18:      	sb	a0, 0x0(a1)
     a1c:      	j	0xa1c <_Z30course_gpu_q22_requantize_int8xfPa+0x2ec>
     a20:      	sw	zero, 0x48(sp)
     a24:      	li	a0, 0x1
     a28:      	sw	a0, 0x30(sp)
     a2c:      	j	0xa2c <_Z30course_gpu_q22_requantize_int8xfPa+0x2fc>
     a30:      	j	0xa30 <_Z30course_gpu_q22_requantize_int8xfPa+0x300>
     a34:      	j	0xa34 <_Z30course_gpu_q22_requantize_int8xfPa+0x304>
     a38:      	lw	a0, 0x48(sp)
     a3c:      	lw	ra, 0x4c(sp)
     a40:      	addi	sp, sp, 0x50
     a44:      	ret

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

00001260 <_ZL7rne_divxx>:
    1260:      	addi	sp, sp, -0x20
    1264:      	sw	ra, 0x1c(sp)
    1268:      	sw	s0, 0x18(sp)
    126c:      	sw	s1, 0x14(sp)
    1270:      	sw	s2, 0x10(sp)
    1274:      	sw	s3, 0xc(sp)
    1278:      	sw	s4, 0x8(sp)
    127c:      	mv	s1, a3
    1280:      	mv	s2, a2
    1284:      	mv	s0, a1
    1288:      	auipc	ra, 0x0
    128c:      	jalr	ra <_ZL7rne_divxx+0x28>
    1290:      	mv	s3, a0
    1294:      	mv	s4, a1
    1298:      	mv	a2, s2
    129c:      	mv	a3, s1
    12a0:      	auipc	ra, 0x0
    12a4:      	jalr	ra <_ZL7rne_divxx+0x40>
    12a8:      	mul	a2, a0, s1
    12ac:      	mulhu	a3, a0, s2
    12b0:      	mul	a4, a1, s2
    12b4:      	mul	a5, a0, s2
    12b8:      	add	a2, a3, a2
    12bc:      	sltu	a3, s3, a5
    12c0:      	sub	a4, s4, a4
    12c4:      	sub	a5, s3, a5
    12c8:      	sub	a4, a4, a2
    12cc:      	sub	a4, a4, a3
    12d0:      	slli	a4, a4, 0x1
    12d4:      	srli	a2, a5, 0x1f
    12d8:      	or	a2, a4, a2
    12dc:      	slli	a3, a5, 0x1
    12e0:      	beq	a2, s1, 0x12e0 <_ZL7rne_divxx+0x80>
    12e4:      	sltu	a4, s1, a2
    12e8:      	beqz	a4, 0x12e8 <_ZL7rne_divxx+0x88>
    12ec:      	j	0x12ec <_ZL7rne_divxx+0x8c>
    12f0:      	sltu	a4, s2, a3
    12f4:      	bnez	a4, 0x12f4 <_ZL7rne_divxx+0x94>
    12f8:      	andi	a4, a0, 0x1
    12fc:      	beqz	a4, 0x12fc <_ZL7rne_divxx+0x9c>
    1300:      	xor	a3, a3, s2
    1304:      	xor	a2, a2, s1
    1308:      	or	a2, a3, a2
    130c:      	bnez	a2, 0x130c <_ZL7rne_divxx+0xac>
    1310:      	addi	a0, a0, 0x1
    1314:      	seqz	a2, a0
    1318:      	add	a1, a1, a2
    131c:      	bgez	s0, 0x131c <_ZL7rne_divxx+0xbc>
    1320:      	snez	a2, a0
    1324:      	neg	a1, a1
    1328:      	sub	a1, a1, a2
    132c:      	neg	a0, a0
    1330:      	lw	ra, 0x1c(sp)
    1334:      	lw	s0, 0x18(sp)
    1338:      	lw	s1, 0x14(sp)
    133c:      	lw	s2, 0x10(sp)
    1340:      	lw	s3, 0xc(sp)
    1344:      	lw	s4, 0x8(sp)
    1348:      	addi	sp, sp, 0x20
    134c:      	ret

00001350 <_ZL24gpu_signed_magnitude_i32i>:
    1350:      	addi	sp, sp, -0x10
    1354:      	sw	a0, 0xc(sp)
    1358:      	lw	a0, 0xc(sp)
    135c:      	sw	a0, 0x8(sp)
    1360:      	lw	a0, 0x8(sp)
    1364:      	srai	a0, a0, 0x1f
    1368:      	sw	a0, 0x4(sp)
    136c:      	lw	a0, 0x8(sp)
    1370:      	lw	a1, 0x4(sp)
    1374:      	xor	a0, a0, a1
    1378:      	sub	a0, a0, a1
    137c:      	addi	sp, sp, 0x10
    1380:      	ret

Disassembly of section .text._Z3abss:

00000000 <_Z3abss>:
       0:      	slli	a1, a0, 0x10
       4:      	srai	a1, a1, 0x1f
       8:      	xor	a0, a0, a1
       c:      	sub	a0, a0, a1
      10:      	slli	a0, a0, 0x10
      14:      	srai	a0, a0, 0x10
      18:      	ret

Disassembly of section .text._Z3absi:

00000000 <_Z3absi>:
       0:      	srai	a1, a0, 0x1f
       4:      	xor	a0, a0, a1
       8:      	sub	a0, a0, a1
       c:      	ret

Disassembly of section .text._Z3absl:

00000000 <_Z3absl>:
       0:      	srai	a1, a0, 0x1f
       4:      	xor	a0, a0, a1
       8:      	sub	a0, a0, a1
       c:      	ret
