"""Actual SDK32 types, separate translation units, defined aliases and bad sources."""
import json,struct,subprocess
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.tests import game_menu_action_dispatch_151e4bd8_guest as g
BODY,DECL=r.BODY,r.DECL
from tools.tests.test_game_projected_packet_draw import native_command
EXTERNS='''extern u8 D_8008FE2C,D_800BEAC1,D_8008FDA4,D_800E0B94,D_8008FD80,D_800D2E40,D_800E0A86;
extern s8 D_8008FD8C,D_8008FD90;
extern s32 D_800E0A90;
extern s8 *D_8008FDD4;
void func_1501C730(s32,s32,s32,s32,s32);
void func_151E557C(void);
'''
def main():
 assert BODY.rstrip() in (r.O/'selected-source.c').read_text();cases=[c for c in g.corpus() if not c.phase];blob=bytearray()
 for c in cases:
  initial=g.fixture(c);after,calls=g.reference(initial,c);ptr=g.read(after,g.SYMS['D_8008FDD4']);kind=1 if ptr==g.OTHER else 2 if c.alias else 0
  values=[c.selector,c.mask,c.defer,c.alias,c.mutation,c.seed,c.sequence_pattern]+[g.read(m,g.SYMS[name],n) for m in (initial,after) for name,n in g.FIELDS]+[len(calls)]+(list(calls[0][1]) if calls else [0]*5)+[g.read(initial,g.MARK),g.read(after,g.MARK),kind]
  assert len(values)==46;blob.extend(struct.pack('<46I',*values))
 rows=r.O/'native-rows.bin';rows.write_bytes(blob);asm=r.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 signed=lambda n:((n&255)^128)-128;menu='{'+','.join(str(signed(x)) for x in g.p.MENU_DATA)+'}';unsigned='{'+','.join(str(x) for x in g.p.MENU_DATA)+'}';sequences='{'+','.join(str(x[0]) for x in struct.iter_unpack('>h',g.p.SEQUENCE_DATA))+'}'
 fixture=r.O/'native-fixture.c';fixture.write_text((r.O/'native_fixture.c.in').read_text().replace('@@MENU@@',menu).replace('@@MENU_UNSIGNED@@',unsigned).replace('@@SEQUENCES@@',sequences).replace('@@CASES@@',str(len(cases))))
 stale=BODY.replace('    s8 action;','    s8 action;\n    s8 selector;').replace('    action = D_800AB68C[menu[0x42] * 10 + 7];','    selector = menu[0x42];\n    action = D_800AB68C[selector * 10 + 7];').replace('D_800AB68C[menu[0x42] * 10 + 5]','D_800AB68C[selector * 10 + 5]')
 controls={'wrong-mask':BODY.replace('0xF369','0xF36B'),'wrong-gate':BODY.replace('+ 5] >= 0','+ 5] > 0'),'wrong-player-predicate':BODY.replace('D_800E0AC0 == 1','D_800E0AC0 != 0'),'wrong-player-threshold':BODY.replace('multiplePlayers >= 2','multiplePlayers > 2'),'wrong-special-action':BODY.replace('action == -2','action == -1'),'wrong-sequence-stride':BODY.replace('action * 2','action'),'unsigned-sequence':BODY.replace('sequence = D_800AB7BC[action * 2]','sequence = (u16)D_800AB7BC[action * 2]'),'missing-finalizer':BODY.replace('    func_151E557C();\n',''),'premature-completion':BODY.replace('    func_1501C730(6, sequence, 0, 0, 1);','    D_8008FD8C = 1;\n    D_8008FD90 = 1;\n    func_1501C730(6, sequence, 0, 0, 1);').replace('    D_8008FD8C = 1;\n    D_8008FD90 = 1;\n}', '}'),'stale-selector':stale}
 assert all(x!=BODY for x in controls.values());results=[]
 for opt,label,body in [(o,'selected',BODY) for o in ('O0','O2','O3')]+[('O2',k,v) for k,v in controls.items()]:
  source=r.O/('native-'+label+'-'+opt+'.c');source.write_text('#include <ultra64.h>\n'+DECL.replace('extern u16 D_8008FDC0;\n','')+EXTERNS+'#include "native-button-view.h"\n'+body+'\n');binary=source.with_suffix('');command=native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(fixture),str(asm)]
  q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
  q=subprocess.run([str(binary)],capture_output=True,timeout=30);assert q.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,q.returncode,q.stderr)
  d=subprocess.check_output(['objdump','-d',str(binary)],text=True);entry=d.split('<_start>:',1)[1].split('\n\n',1)[0];assert '$0xfffffff0,%esp' in entry and 'call' in entry and '<run_fixture>' in entry
  results.append(dict(label=label,profile=opt,exit=q.returncode));print(label,opt,q.returncode,flush=True)
 q=dict(function=r.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],SDK32_width_assertions=True,separate_translation_units=True,strict_aliasing=True,trapping_UBSan=True,defined_enclosing_button_alias=True,native_button_global_projected_to_real_u16_subobject=True,linker_alias_not_used=True,guest_big_endian_to_native_high_byte_mapping=True,signed_sequence_boundaries=True,all_five_scene_words_public_fields_menu_and_guard_bytes_checked=True,native_entry_real_aligned_C_call=True,negative_controls=len(controls),results=results,source_installed=False,matching_credit=0)
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
