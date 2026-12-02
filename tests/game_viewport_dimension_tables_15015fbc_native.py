"""Typed SDK32 tables at coherent linker aliases, strict aliasing and trapping UBSan."""
import hashlib,json,struct,subprocess
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools.tests import game_viewport_dimension_tables_15015fbc_guest as g
def state(m):
 out=bytearray(g.data(m,g.BASE-32,176))
 for off in(0,4,8,12,16,24,28,32,36,40):at=32+off;out[at:at+4]=out[at:at+4][::-1]
 for off in range(48,128,2):at=32+off;out[at:at+2]=out[at:at+2][::-1]
 return out
def selected_body():
 text=(r.O/'selected-source.c').read_text();a=text.index('extern s32 D_800BE658,');return text[a:]
def main():
 cases=[c for c in g.corpus()if not c.phase];blob=bytearray()
 for c in cases:
  before=g.fixture(c);after,answer=g.reference(before,c);blob.extend(struct.pack('<3I',g.u32(c.width),g.u32(c.height),answer));blob.extend(state(before));blob.extend(state(after))
 rows=r.O/'native-rows.bin';rows.write_bytes(blob);asm=r.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows,fixture_end\nfixture_rows:\n.incbin "'+rows.relative_to(r.R).as_posix()+'"\nfixture_end:\n.section .note.GNU-stack,"",@progbits\n');source=selected_body();template=(r.O/'native_fixture.c.in').read_text().replace('@@CASES@@',str(len(cases)))
 controls={'wrong-width-half':source.replace('width >> 1','width >> 2'),'wrong-height-half':source.replace('height >> 1','height >> 2'),'wrong-three-quarter-factor':source.replace('quarterHeight * 3','quarterHeight * 2'),'wrong-middle-bound':source.replace('(u32)&D_800BE658','(u32)&D_800BE660'),'wrong-two-row-extent':source.replace('D_800BE654 + 4','D_800BE654 + 2'),'wrong-viewport-coordinate':source.replace('points[24] = halfWidth','points[24] = quarterWidth'),'wrong-return':source.replace('return halfWidth;','return halfWidth + 1;'),'wrong-final-coordinate':source.replace('points[39] = halfHeight','points[39] = 0')};assert all(v!=source for v in controls.values());results=[]
 for opt,label,body in[(o,'selected',source)for o in('O0','O2','O3')]+[('O2',k,v)for k,v in controls.items()]:
  p=r.O/('native-'+label+'-'+opt+'.c');p.write_text(template.replace('@@SOURCE@@',body));binary=p.with_suffix('');cmd=['cc','-m32','-'+opt,'-std=c11','-fno-builtin','-fstrict-aliasing','-ffreestanding','-static','-fno-stack-protector','-fno-pie','-no-pie','-nostdlib','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,-e,_start','-Wl,--section-start=.viewport_region=0x800be618','-o',str(binary),str(p),str(asm)]
  q=subprocess.run(cmd,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr);q=subprocess.run([str(binary)],capture_output=True,timeout=30);assert q.returncode in((0,)if label=='selected'else(20,)),(label,opt,q.returncode,q.stderr);results.append(dict(label=label,profile=opt,exit=q.returncode));print(label,opt,q.returncode,flush=True)
 q=dict(function=r.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],trapping_UBSan=True,strict_aliasing=True,exact_two_signed32_argument_type_compiler_checked=True,typed_four_element_dimension_arrays_and40_halfword_table=True,coherent_linker_aliases_to_compatible_subobjects=True,all176_public_bytes_and_return_compared=True,negative_controls=len(controls),rows_bytes=len(blob),rows_SHA256=hashlib.sha256(blob).hexdigest(),fixture_SHA256=hashlib.sha256((r.O/'native_fixture.c.in').read_bytes()).hexdigest(),results=results,source_installed=False,matching_credit=0,scope='Valid SDK32 typed subobjects, fixed nonwrapping addresses, arithmetic signed right shifts and implementation-defined two-complement halfword narrowing. Function ABI is compiler checked. Fixture memory barriers make physical alias observations explicit. No asynchronous/fault/private-register/gameplay claim.')
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
