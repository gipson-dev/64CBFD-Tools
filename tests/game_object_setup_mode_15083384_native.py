"""Compile the exact recovered body with actual SDK layout and effective controls."""
import json,subprocess
from tools.experiments import game_object_setup_mode_15083384_compile as r
BODY=r.BODY
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 assert BODY.rstrip() in (r.O/'selected-source.c').read_text()
 template=(r.O/'native_fixture.c.in').read_text();controls={
 'wrong-or':BODY.replace('unk94 |= 2','unk94 |= 1'),
 'wrong-animation':BODY.replace('animation = 0x76','animation = 0x75'),
 'wrong-linked-byte':BODY.replace('[0x1B2]','[0x1B1]'),
 'wrong-group-flags':BODY.replace('unk94 = 0x3E','unk94 = 0x3F'),
 'wrong-pair-boundary':BODY.replace('difference < 2','difference < 1'),
 'wrong-pair-mask':BODY.replace('~0x14','~0x10'),
 'wrong-group-shift':BODY.replace('>> 2','>> 1'),
 'wrong-helper-mode':BODY.replace('animation, 0.0f, 0','animation, 0.0f, 1'),
 'wrong-helper-float':BODY.replace('animation, 0.0f','animation, 1.0f'),
 'narrowed-mode':BODY.replace('s32 setupId','u8 setupId')}
 assert all(x!=BODY for x in controls.values());results=[]
 for opt,label,body in [(o,'selected',BODY) for o in ('O0','O2','O3')]+[('O2',k,v) for k,v in controls.items()]:
  p=r.O/('native-'+label+'-'+opt+'.c');p.write_text(template.replace('@@SOURCE@@',body));binary=p.with_suffix('')
  command=native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(p)]
  q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('native-'+label+'-'+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
  q=subprocess.run([str(binary)],capture_output=True,timeout=30);assert q.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,q.returncode,q.stderr)
  d=subprocess.check_output(['objdump','-d',str(binary)],text=True);entry=d.split('<_start>:',1)[1].split('\n\n',1)[0];assert 'and' in entry and '$0xfffffff0,%esp' in entry and 'call' in entry and '<run_fixture>' in entry
  results.append(dict(label=label,profile=opt,exit=q.returncode));print(label,opt,q.returncode,flush=True)
 q=dict(function=r.FN,cases=2000,executions=6000,profiles=['O0','O2','O3'],actual_SDK_struct127=True,object_bytes=812,flag_offset=148,linked_pointer_offset=796,strict_aliasing=True,trapping_UBSan=True,all_storage_bytes_and_provider_arguments_checked=True,opaque_byte_storage_extent=448,linked_null_and_four_alias_classes=True,native_entry_real_aligned_C_call=True,negative_controls=len(controls),results=results,source_installed=False,matching_credit=0)
 (r.O/'native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
