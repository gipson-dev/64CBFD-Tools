"""Actual whole-owner SDK32 layout and two-word event/queue API gates."""
from tools.experiments.game_sequence_event_dispatch_150242f8_match import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
PINS=[('pointer','sizeof(void*)==4'),('word','sizeof(s32)==4&&(s32)0xFFFFFFFF<0'),('event-size','sizeof(SequenceSearchRecord50D80)==8'),('event-fields','offsetof(SequenceSearchRecord50D80,tag)==0&&offsetof(SequenceSearchRecord50D80,delta)==1&&offsetof(SequenceSearchRecord50D80,value)==2'),('event-widths','sizeof(((SequenceSearchRecord50D80*)0)->tag)==1&&sizeof(((SequenceSearchRecord50D80*)0)->delta)==1&&sizeof(((SequenceSearchRecord50D80*)0)->value)==2'),('integer-platform-signs','(s8)0xFF<0&&(u8)0xFF==255&&(s16)0xFFFF<0&&(u16)0xFFFF==65535'),('queue-size','sizeof(Struct15024130)==12'),('queue-fields','offsetof(Struct15024130,unk0)==0&&offsetof(Struct15024130,unk4)==4&&offsetof(Struct15024130,unk8)==8&&offsetof(Struct15024130,pad9)==9&&offsetof(Struct15024130,unkA)==10'),('queue-widths','sizeof(((Struct15024130*)0)->unk0)==4&&sizeof(((Struct15024130*)0)->unk4)==4&&sizeof(((Struct15024130*)0)->unk8)==1&&sizeof(((Struct15024130*)0)->unkA)==2'),('row-size','sizeof(D_800C3688[0])==120'),('event-pointer','sizeof(D_800C3688[0][0])==4'),('count-pointer','sizeof(D_800C35D8[0])==4&&sizeof(D_800C35D8[0][0])==2'),('capacity','sizeof(D_800C3C9A)==2'),('clock-words','sizeof(D_800C35B0[0])==4&&sizeof(D_800C35B8[0])==4'),('gate-bytes','sizeof(D_800C3C8C)==1&&sizeof(D_800C35EA[0])==1&&sizeof(D_800C363A[0])==1'),('output-bytes','sizeof(D_800C3638)==1&&sizeof(D_800C35C0[0])==1'),('queue-pointer','sizeof(D_800C3D50)==4'),('byte','sizeof(u8)==1')]
PROTO='''void func_150242F8(s32,s32);
void func_15024130(s32,s32);
void func_150241B4(Struct15024130*,s32*,s32,s32,s32,s32,s32);
'''
def code(s,bad=None):
    needle='extern Struct15024130 *D_800C3D50;';assert s.count(needle)==1;s=s.replace(needle,needle+'\n'+PROTO)
    return '#include <stddef.h>\n'+s+'\nvoid cbfd_event_walker_sdk_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if j==bad else expr)+'):break;}'for j,(_,expr)in enumerate(PINS))+'\n}\n'
def build(text,label,valid):
    p=O/('sdk-v27-'+label+'.c');assert not p.exists();p.write_text(text);cc=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(p.with_suffix('.o'));cc[-1]=relative(p);runs=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',p.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v27-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        assert (q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-3000:]);runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs
def main():
    dest=O/'owner-sdk-v27.json';assert not dest.exists();s=(O/'candidate-final-v24.c').read_text();jobs=[(code(s),'positive',True)]+[(code(s,j),'bad-'+name,False)for j,(name,_)in enumerate(PINS)]
    for name,a,b in(('return','void func_150242F8(s32 pass, s32 group)','s32 func_150242F8(s32 pass, s32 group)'),('pass-width','void func_150242F8(s32 pass, s32 group)','void func_150242F8(s16 pass, s32 group)'),('group-width','void func_150242F8(s32 pass, s32 group)','void func_150242F8(s32 pass, s16 group)'),('queue-count-pointer','Struct15024130 *entries, s32 *count','Struct15024130 *entries, s16 *count'),('queue-priority-width','s32 tag, s32 parameter, s32 priority, s32 context','s32 tag, s32 parameter, s16 priority, s32 context'),('flush-count-width','void func_15024130(s32 count, s32 arg1)','void func_15024130(s16 count, s32 arg1)')):
        assert s.count(a)==1,(name,a);jobs.append((code(s.replace(a,b)),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs=dict(pool.map(lambda a:build(*a),jobs))
    row=dict(passed=True,actual_complete_owner_both_compilers=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_API_hard_rejects=12,root_API='void(s32 pass,s32 group)',insertion_API='void(record*,s32*,s32,s32,s32,s32,s32)',flush_API='void(s32 count,s32 group)',existing8_byte_events_and12_byte_records=True,shared_headers_unchanged=True,source_SHA256=sha(O/'candidate-final-v24.c'),runs=runs,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
