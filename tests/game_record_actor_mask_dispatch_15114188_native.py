"""Typed SDK32 native qualification using independent serialized observations."""
from pathlib import Path
import hashlib,json,struct,subprocess
from tools.experiments import game_record_actor_mask_dispatch_15114188_compile as r
from tools.tests import game_record_actor_mask_dispatch_15114188_guest as g
REGIONS=((g.RECORDS,480),(g.OTHER_RECORDS,480),(g.MASK0,12),(g.MASK1,12),(g.COUNT,4),(g.BASE,4),(g.MASKS,4),(g.MARK,16))
WORDS={g.COUNT,g.BASE,g.MASKS,*[g.MARK+4*i for i in range(4)],*[p+4*i for p in(g.MASK0,g.MASK1)for i in range(3)],*[p+160*i+120 for p in(g.RECORDS,g.OTHER_RECORDS)for i in range(3)]}
def little_regions(m):
 out=bytearray()
 for p,n in REGIONS:
  blob=bytearray(g.data(m,p,n))
  for w in WORDS:
   if p<=w and w+4<=p+n:blob[w-p:w-p+4]=blob[w-p:w-p+4][::-1]
  out.extend(blob)
 assert len(out)==1012;return bytes(out)
def selected_body():
 text=(r.R/r.MANIFEST['source']).read_text()if getattr(r,'LIVE',False)else(r.O/'selected-source.c').read_text()
 a=text.index('typedef void (*RecordActorCallback13D350)');b=text.index('\ns32 func_15114348',a);body=text[a:b].rstrip()+'\n'
 first='typedef void (*RecordActorCallback13D350)(u8 *, u8 *, u8 *);\n';assert body.startswith(first);return body[len(first):]
def main():
 cases=[c for c in g.corpus()if not c.phase and not c.alias and not c.lazy];blob=bytearray()
 for c in cases:
  before=g.fixture(c);after,calls=g.reference(before,c);blob.extend(struct.pack('<III',c.mode,c.seed,len(calls)))
  for m in(before,after):blob.extend(little_regions(m));blob.extend(m[g.ACTORS+i*812+295]for i in range(26))
  for t,args in calls:blob.extend(struct.pack('<6I',len(args),t,*args,*([0]*(4-len(args)))))
 rows=r.O/'native-rows.bin';rows.write_bytes(blob);asm=r.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows, fixture_end\nfixture_rows:\n.incbin "'+rows.relative_to(r.R).as_posix()+'"\nfixture_end:\n.section .note.GNU-stack,"",@progbits\n')
 source=selected_body();template=(r.O/'native_fixture.c.in').read_text();assert template.count('@@SOURCE@@')==1;template=template.replace('@@CASES@@',str(len(cases)))
 controls={
  'wrong-actor-bound':source.replace('actorIndex < 25','actorIndex < 24'),
  'pending-bit-not-cleared':source.replace('D_800DBF94[recordIndex] ^=','D_800DBF94[recordIndex] |='),
  'wrong-dispatch-gate':source.replace('record[0x92] != 0','record[0x92] == 0'),
  'wrong-actor-gate':source.replace('!= 0xFF','!= 0xFE'),
  'wrong-record-base-context':source.replace('actorIndex * 0x32C, D_800DBEF4);','actorIndex * 0x32C, D_800DBEF4 + 4);'),
  'wrong-final-clear':source.replace('~0x8C','~0x88'),
  'lost-synchronization-gate':source.replace('!(record[0x4F] & 8)','1')}
 assert all(body!=source for body in controls.values())
 sections={'.cbfd_r0':g.RECORDS,'.cbfd_r1':g.OTHER_RECORDS,'.cbfd_m0':g.MASK0,'.cbfd_m1':g.MASK1,'.cbfd_actors':g.ACTORS,'.cbfd_count':g.COUNT,'.cbfd_base':g.BASE,'.cbfd_masks':g.MASKS,'.cbfd_mark':g.MARK,'.cbfd_cb0':g.SERVICES[0],'.cbfd_cb1':g.SERVICES[1],'.cbfd_helper':g.HELPER}
 helper_script=r.O/'native-helper.ld';helper_script.write_text('SECTIONS { .cbfd_helper '+hex(g.HELPER)+' : SUBALIGN(4) { *(.cbfd_helper) } } INSERT AFTER .text;\n');sections.pop('.cbfd_helper')
 results=[]
 for opt,label,body in[(o,'selected',source)for o in('O0','O2','O3')]+[('O2',k,v)for k,v in controls.items()]:
  p=r.O/('native-'+label+'-'+opt+'.c');p.write_text(template.replace('@@SOURCE@@',body));binary=p.with_suffix('')
  command=['cc','-m32','-'+opt,'-std=c11','-msse2','-mfpmath=sse','-mstackrealign','-falign-functions=4','-fexcess-precision=standard','-fno-builtin','-fstrict-aliasing','-ffp-contract=off','-ffreestanding','-static','-fno-stack-protector','-fno-pie','-no-pie','-nostdlib','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,-e,_start','-Wl,-T,'+str(helper_script),*[f'-Wl,--section-start={n}={hex(v)}'for n,v in sections.items()],'-o',str(binary),str(p),str(asm)]
  q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
  q=subprocess.run([str(binary)],capture_output=True,timeout=40);assert q.returncode in((0,)if label=='selected'else(19,20,21)),(label,opt,q.returncode,q.stdout,q.stderr)
  results.append(dict(label=label,profile=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,profiles=['O0','O2','O3'],trapping_UBSan=True,strict_aliasing=True,typed_160byte_records_and_three_pointer_callbacks=True,zero_argument_void_entrypoint=True,all22124_public_bytes_checked_without_hash_comparison=True,all26_actor_rows_and_both_record_mask_banks_checked=True,call_arguments_and_order_checked=True,negative_controls=len(controls),native_guest_addresses_verified=True,rows_bytes=len(blob),rows_SHA256=hashlib.sha256(blob).hexdigest(),fixture_SHA256=hashlib.sha256((r.O/'native_fixture.c.in').read_bytes()).hexdigest(),results=results,source_installed=False,matching_credit=0,scope='Valid separate native C objects. Guest-only overlapping backing and emitted fault handling are outside this native qualification.')
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
