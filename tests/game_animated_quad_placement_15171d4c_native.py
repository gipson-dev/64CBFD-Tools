"""Typed SDK32 geometry, dimension aliases and opaque provider contracts."""
import hashlib,json,math,struct,subprocess
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools.tests import game_animated_quad_placement_15171d4c_guest as g
REGIONS=((g.RECORD,96),(g.ASSETS,4096),(g.TABLE,1024),(g.MARK,16))
HALVES={g.RECORD+16+16*v+o for v in range(4)for o in(0,2,4,6,8,10)}|{g.RECORD+o for o in(0x50,0x52,0x54,0x56)}|{g.ASSETS+16*v+o for v in range(256)for o in(6,8)}
WORDS={g.TABLE+4*i for i in range(256)}|{g.MARK+4*i for i in range(4)}
def native_bytes(m,p,n):
 b=bytearray(g.data(m,p,n))
 for a,z in[(a,2)for a in HALVES]+[(a,4)for a in WORDS]:
  if p<=a and a+z<=p+n:b[a-p:a-p+z]=b[a-p:a-p+z][::-1]
 return b
def state(m):return b''.join(native_bytes(m,p,n)for p,n in REGIONS)
def cases():
 for c in g.corpus():
  if c.phase or c.lazy or c.alias not in(0,2):continue
  # No portable C floating-to-integer claim outside the valid conversion range.
  if c.allocated and c.flags&2:
   try:g.reference(g.fixture(c),c)
   except AssertionError:continue
  yield c
def selected_body():
 text=(r.O/'selected-source.c').read_text();a=text.index('extern u8 *D_8008CA4C[];');b=text.index('\nextern s32 D_800BE9E4;',a);return text[a:b].rstrip()+'\n'
def main():
 cs=list(cases());blob=bytearray()
 for c in cs:
  before=g.fixture(c);after,calls,obs=g.reference(before,c);blob.extend(struct.pack('<9I',c.allocated,g.u32(c.ground),c.mode,c.seed,c.record_index,c.width,c.height,c.alias,len(calls)));blob.extend(struct.pack('<14I',*g.args(c)));blob.extend(state(before));blob.extend(state(after))
  for(t,args),(ot,rec,mark)in zip(calls,obs):
   assert ot==t and rec is not None
   values=list(args)
   # The native typed provider observes u8 imageControl; the guest checks the
   # complete physical LHU word separately, including its otherwise unused bits.
   if t==g.GROUND:values[7]&=255
   blob.extend(struct.pack('<10I',t,len(args),*values,*([0]*(8-len(args)))));mem={g.RECORD+i:v for i,v in enumerate(rec)};mem.update({g.MARK+i:v for i,v in enumerate(mark)});blob.extend(native_bytes(mem,g.RECORD,96));blob.extend(native_bytes(mem,g.MARK,16))
 rows=r.O/'native-rows.bin';rows.write_bytes(blob);asm=r.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows,fixture_end\nfixture_rows:\n.incbin "'+rows.relative_to(r.R).as_posix()+'"\nfixture_end:\n.section .note.GNU-stack,"",@progbits\n')
 source=selected_body();template=(r.O/'native_fixture.c.in').read_text().replace('@@CASES@@',str(len(cs)))
 controls={'wrong-flag':source.replace('(flags & 2)','(flags & 1)'),'wrong-lifetime':source.replace('func_15171CA0(lifetime, color','func_15171CA0(lifetime + 1, color'),'wrong-record-selector':source.replace('D_8008CA4C[record->imageIndex]','D_8008CA4C[imageIndex]'),'wrong-scale':source.replace('scaleValue = scale;','scaleValue = scale + 1;'),'wrong-origin':source.replace('= 0x2000;','= 0x1000;'),'wrong-width-bias':source.replace('(width + 0x100)','(width + 0x101)'),'missing-release':source.replace('func_1516972C((struct102 *)record);',';')}
 assert all(x!=source for x in controls.values())
 sections={'.quad_record':g.RECORD,'.quad_headers':g.ASSETS,'.quad_table':g.TABLE,'.quad_mark':g.MARK};results=[]
 for opt,label,body in[(o,'selected',source)for o in('O0','O2','O3')]+[('O2',k,v)for k,v in controls.items()]:
  p=r.O/('native-'+label+'-'+opt+'.c');p.write_text(template.replace('@@SOURCE@@',body));binary=p.with_suffix('');cmd=['cc','-m32','-'+opt,'-msse2','-mfpmath=sse','-std=c11','-fno-builtin','-fstrict-aliasing','-ffreestanding','-static','-fno-stack-protector','-fno-pie','-no-pie','-nostdlib','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,-e,_start',*[f'-Wl,--section-start={n}={hex(v)}'for n,v in sections.items()],'-o',str(binary),str(p),str(asm)]
  q=subprocess.run(cmd,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode in((0,)if label=='selected'else(19,20)),(label,opt,q.returncode,q.stderr);results.append(dict(label=label,profile=opt,exit=q.returncode));print(label,opt,q.returncode,flush=True)
 q=dict(function=r.FN,cases=len(cs),executions=len(cs)*3,profiles=['O0','O2','O3'],trapping_UBSan=True,strict_aliasing=True,exact_fourteen_argument_void_type_compiler_checked=True,typed_SDK32_Vtx_and_96byte_record=True,typed_header_dimensions=True,compatible_signed_unsigned_halfword_header_alias=True,all_public_bytes_call_arguments_provider_observations_equal=True,negative_controls=len(controls),rows_bytes=len(blob),rows_SHA256=hashlib.sha256(blob).hexdigest(),fixture_SHA256=hashlib.sha256((r.O/'native_fixture.c.in').read_bytes()).hexdigest(),results=results,source_installed=False,matching_credit=0,scope='Valid aligned SDK32 objects and signed-32 floating conversion results; SSE single precision, trapping UBSan, strict aliasing. Header alias 2 points at compatible signed/unsigned halfwords. Guest-only aliases and full physical u8-provider input words are separate. No enabled-trap/FCSR/provider-implementation/gameplay claim.')
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
