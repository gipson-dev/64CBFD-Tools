"""Typed SDK32 callback and object qualification with independently serialized expectations."""
from pathlib import Path
import hashlib,json,struct,subprocess
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools.tests import game_actor_matrix_history_draw_151895f4_guest as g
REGIONS=((g.DRAW,24),(g.OTHER,24),(g.PAGE,1),(g.MATRIX,4),(g.ALPHA,1),(g.MARK,16))
WORDS={g.MATRIX,*[p+off for p in(g.DRAW,g.OTHER)for off in(4,8,12,16,20)],*[g.MARK+4*i for i in range(4)]}
def state(m,c):
 out=bytearray()
 for p,n in REGIONS:
  blob=bytearray(g.data(m,p,n))
  for a in WORDS:
   if p<=a and a+4<=p+n:blob[a-p:a-p+4]=blob[a-p:a-p+4][::-1]
  out.extend(blob)
 for i in range(-1,27):
  p=g.ACTORS+i*812;tag=m.get(p+4,(4*29+c.seed*11+90)&255);flag=g.read(m,p+148)if p+148 in m else int.from_bytes(bytes((j*29+c.seed*11+90)&255 for j in range(148,152)),'big')
  out.extend(struct.pack('<BI',tag,flag))
 assert len(out)==210;return out
def cases():
 for c in g.corpus():
  if c.phase or c.alias or c.lazy or c.offset%812 or not-812<=c.offset<=26*812 or c.matrices not in(0,1,2):continue
  page=(c.page+3)&255 if c.mode&4 else c.page;count=c.count^1 if c.mode&1 and c.count else c.count
  maximum=c.matrices*(page*c.stride+max(count-1,0))
  if maximum<1024:yield c
def selected_body():
 text=(r.R/r.MANIFEST['source']).read_text()if getattr(r,'LIVE',False)else(r.O/'selected-source.c').read_text();a=text.index('extern u8 D_800CC2D0[];');b=text.index('\n/* Draw matrix records with a temporary opacity ramp',a);return text[a:b].rstrip()+'\n'
def main():
 cs=list(cases());blob=bytearray()
 for c in cs:
  before=g.fixture(c);after,calls,obs,answer=g.reference(before,c);blob.extend(struct.pack('<6I',c.mode,c.seed,g.u32(c.view),g.u32(c.matrices),len(calls),answer));blob.extend(state(before,c));blob.extend(state(after,c))
  for(t,args),snapshot in zip(calls,obs):
   values=list(args)
   if t==g.H1:values[1]=0
   blob.extend(struct.pack('<11I',t,len(args),*values,*([0]*(5-len(args))),*snapshot[1:]))
 rows=r.O/'native-rows.bin';rows.write_bytes(blob);asm=r.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows,fixture_end\nfixture_rows:\n.incbin "'+rows.relative_to(r.R).as_posix()+'"\nfixture_end:\n.section .note.GNU-stack,"",@progbits\n')
 source=selected_body();template=(r.O/'native_fixture.c.in').read_text().replace('@@CASES@@',str(len(cs)))
 controls={'wrong-empty-gate':source.replace('initialCount == 0','initialCount == 1'),'wrong-actor-bound':source.replace('actorIndex < 25','actorIndex < 24'),'wrong-matrix-stride':source.replace('(current << 6)','(current << 5)'),'wrong-final-flags':source.replace('= savedFlags;','= savedFlags ^ 1;'),'wrong-view-word':source.replace('actorIndex, view, 4, 1','actorIndex, view + 1, 4, 1'),'lost-actor-reload':source.replace('((u8 *)draw->key)','D_800CC2D0'),'late-step-capture':source.replace('    matrices = func_1502DB20(((u8 *)draw->key)[4]);','    matrices = func_1502DB20(((u8 *)draw->key)[4]);\n    step = draw->opacity;'),'wrong-matrix-increment':source.replace('current += matrices;','current += 1;')}
 assert all(x!=source for x in controls.values())
 sections={'.cbfd_r0':g.DRAW,'.cbfd_r1':g.OTHER,'.cbfd_page':g.PAGE,'.cbfd_matrix':g.MATRIX,'.cbfd_alpha':g.ALPHA,'.cbfd_mark':g.MARK,'.cbfd_actors':g.ACTORS-812,'.cbfd_buffer0':g.BUFFER0,'.cbfd_buffer1':g.BUFFER1,'.cbfd_cursor':g.CURSOR};results=[]
 for opt,label,body in[(o,'selected',source)for o in('O0','O2','O3')]+[('O2',k,v)for k,v in controls.items()]:
  p=r.O/('native-'+label+'-'+opt+'.c');p.write_text(template.replace('@@SOURCE@@',body));binary=p.with_suffix('');cmd=['cc','-m32','-'+opt,'-std=c11','-fno-builtin','-fstrict-aliasing','-ffreestanding','-static','-fno-stack-protector','-fno-pie','-no-pie','-nostdlib','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,-e,_start',*[f'-Wl,--section-start={n}={hex(v)}'for n,v in sections.items()],'-o',str(binary),str(p),str(asm)]
  q=subprocess.run(cmd,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode in((0,)if label=='selected'else(19,20)),(label,opt,q.returncode,q.stderr);results.append(dict(label=label,profile=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cs),executions=len(cs)*3,profiles=['O0','O2','O3'],trapping_UBSan=True,strict_aliasing=True,exact_caller_callback_type_compiler_checked=True,valid_first_member_extended_nodes=True,typed_actor_flags_and_two1024_matrix_arrays=True,all_actor_record_global_marker_cursor_and_matrix_bytes_checked_without_hash_comparison=True,all_call_arguments_and_provider_observations_checked=True,native_physical_output_pointer_checked_nonnull_aligned_and_used_by_typed_provider=True,negative_controls=len(controls),rows_bytes=len(blob),rows_SHA256=hashlib.sha256(blob).hexdigest(),fixture_SHA256=hashlib.sha256((r.O/'native_fixture.c.in').read_bytes()).hexdigest(),results=results,source_installed=False,matching_credit=0,scope='Valid SDK32 objects, aligned actor rows, and in-bounds matrix arrays. Guest-only aliases, extreme wrapping pointers and exact guest stack addresses are qualified separately.')
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
