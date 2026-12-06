"""SDK32 strict-alias/UBSan replay of the exact defined-width decoder body."""
from tools.tests.game_visibility_bitplane_150a6760_match_reference import *
from tools.tests import game_visibility_bitplane_150a6760_native as old
from tools.tests.test_game_projected_packet_draw import native_command

def main():
    old.g.cases=cases;old.g.reference=reference
    # The historical builder is a pure fixture generator. It reads its body;
    # no historical main/writer is invoked, and the body is replaced below.
    source,old_body=old.program()
    complete=(O/'selected-source-v8.c').read_text();start=complete.index('void func_150A6760(');end=complete.index('/* The original loop export',start)
    body=complete[start:end].strip().replace('func_150A6760(','subject(')+'\n'
    assert source.count(old_body)==1
    source=source.replace(old_body,body).replace('D_800DBE30[32]','D_800DBE30[64]').replace('i<32;i++)D_800DBE30','i<64;i++)D_800DBE30')
    assert 'remaining & 31'in body and body.count('plane & 31')==2 and 'u32 remaining;'in body
    profiles={}
    def run(text,label,opt):
        file=O/(label+'.c');assert not file.exists();file.write_text(text)
        exe=O/(label+opt);command=native_command(opt)+['-fstrict-aliasing',str(file),'-o',str(exe)]
        assert any('sanitize=undefined'in x for x in command),command
        q=subprocess.run(command,cwd=R,capture_output=True,text=True)
        (O/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        q=subprocess.run([str(exe)],capture_output=True,timeout=60)
        (O/(label+'-result.json')).write_text(json.dumps(dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),command=command),indent=2)+'\n')
        return q
    for opt in('-O0','-O2','-O3'):
        result=run(source,'native-v3-'+opt[1:],opt)
        assert(result.returncode,result.stdout,result.stderr)==(0,b'',b''),(opt,result.returncode,result.stderr[:1500])
        profiles[opt]=dict(cases=len(cases()),SDK32=True,UBSan=True,strict_aliasing=True)
    controls={
        'wrong-plane-mask':body.replace('~(1U << (plane & 31))','~(1U << ((plane ^ 1) & 31))'),
        'unmasked-stream-shift':body.replace('current >> (remaining & 31)','current >> remaining'),
        'wrong-byte-boundary':body.replace('remaining = 7;','remaining = 6;')}
    outcomes={}
    for label,changed in controls.items():
        assert changed!=body
        result=run(source.replace(body,changed),'control-v3-'+label,'-O2')
        assert result.returncode!=0,(label,result.returncode)
        if label=='unmasked-stream-shift':assert result.returncode==-4,('Expected configured UBSan trap',result.returncode)
        outcomes[label]=dict(returncode=result.returncode,UBSan_shift_control=label=='unmasked-stream-shift')
    row=dict(passed=True,profiles=profiles,executions=len(cases())*3+6,effective_controls=outcomes,source_SHA256=sha(O/'selected-source-v8.c'),all_three_shift_counts_defined=True,unsigned_counter_wrap=True,source_installed=False,matching_credit=0,limits='Allocated SDK32 fixtures, three GCC profiles and UBSan; no unrestricted alias, full instruction/caller/fault/hardware/gameplay acceptance.')
    (O/'native-progress-v3.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
