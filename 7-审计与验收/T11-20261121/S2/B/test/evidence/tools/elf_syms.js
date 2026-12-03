// elf_syms.js — tester 自写的 ELF32 .symtab 解析（本机 PATH 无 riscv64-unknown-elf-nm）
// 用法: node elf_syms.js <bios.elf>  -> 逐行 name,value,size,type,bind,shndx（等价于 nm -n 的符号表部分）
const fs=require("fs");const p=process.argv[2];const b=fs.readFileSync(p);
if(b.readUInt32BE(0)!==0x7f454c46||b[4]!==1)throw new Error("not ELF32");
const shoff=b.readUInt32LE(0x20),shent=b.readUInt16LE(0x2e),shnum=b.readUInt16LE(0x30),shstrndx=b.readUInt16LE(0x32);
const secs=[];for(let i=0;i<shnum;i++){const o=shoff+i*shent;secs.push({nameOff:b.readUInt32LE(o),type:b.readUInt32LE(o+4),off:b.readUInt32LE(o+16),size:b.readUInt32LE(o+20),link:b.readUInt32LE(o+24)});}
const sh=secs[shstrndx];const shstr=b.subarray(sh.off,sh.off+sh.size);
const nm=x=>{let e=x;while(shstr[e]!==0)e++;return shstr.subarray(x,e).toString();};
const st=secs.find(s=>nm(s.nameOff)===".symtab");const strb=b.subarray(secs[st.link].off,secs[st.link].off+secs[st.link].size);
for(let o=st.off;o<st.off+st.size;o+=16){const no=b.readUInt32LE(o),v=b.readUInt32LE(o+4),sz=b.readUInt32LE(o+8),info=b[o+12],shndx=b.readUInt16LE(o+14);let e=no;while(strb[e]!==0)e++;const name=no?strb.subarray(no,e).toString():"";if(name)console.log([name,"0x"+v.toString(16),sz,info&0xf,info>>4,shndx].join(","));}
