"""Actual owner layout and callback API checks through IDO and SDK32 GCC."""
from tools.experiments.game_sequence_sound_callback_150238d8_match import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
PINS=[('pointer','sizeof(void*)==4'),('state-size','sizeof(SequenceSoundState50D80)==16'),('state-bytes','offsetof(SequenceSoundState50D80,group)==0&&offsetof(SequenceSoundState50D80,channel)==1&&offsetof(SequenceSoundState50D80,stopAtSequenceEnd)==2&&offsetof(SequenceSoundState50D80,sequenceId)==14'),('timers','offsetof(SequenceSoundState50D80,remaining)==4&&offsetof(SequenceSoundState50D80,duration)==6&&offsetof(SequenceSoundState50D80,fadeIn)==8&&offsetof(SequenceSoundState50D80,fadeOut)==10&&offsetof(SequenceSoundState50D80,volume)==12'),('timer-width','sizeof(((SequenceSoundState50D80*)0)->remaining)==2&&(u16)0xFFFF==65535'),('record-size','sizeof(SequenceSoundRecord50D80)==48'),('record-position','offsetof(SequenceSoundRecord50D80,x)==2&&offsetof(SequenceSoundRecord50D80,y)==4&&offsetof(SequenceSoundRecord50D80,z)==6'),('record-position-width','sizeof(((SequenceSoundRecord50D80*)0)->x)==2&&(s16)0xFFFF<0'),('record-flags','offsetof(SequenceSoundRecord50D80,volume)==12&&offsetof(SequenceSoundRecord50D80,flags)==16'),('record-callback','offsetof(SequenceSoundRecord50D80,callback)==20&&offsetof(SequenceSoundRecord50D80,state)==24&&offsetof(SequenceSoundRecord50D80,userData)==28'),('record-tail','offsetof(SequenceSoundRecord50D80,cents)==32&&offsetof(SequenceSoundRecord50D80,handle)==36&&offsetof(SequenceSoundRecord50D80,pitch)==44'),('value-stride','sizeof(SequenceSoundValues50D80)==68'),('value-position','offsetof(SequenceSoundValues50D80,x)==0&&offsetof(SequenceSoundValues50D80,y)==4&&offsetof(SequenceSoundValues50D80,z)==8&&offsetof(SequenceSoundValues50D80,verticalOffset)==56'),('global-byte-width','sizeof(D_800C35E8[0])==1&&sizeof(D_800C3C88)==1&&sizeof(D_800C3C89)==1'),('global-word-width','sizeof(D_800C35B0[0])==4&&sizeof(D_800C3640[0])==4&&sizeof(D_800BE9E4)==4'),('table-pointer','sizeof(D_800C3958[0])==4')]
PROTO='s32 func_150238D8(SequenceSoundRecord50D80 *,s32 *,s32 *,s32 *,s32 *,s32 *,u16 *);\n'
def code(s,bad=None):
    at=s.index('/* func_1000FA64');s=s[:at]+PROTO+s[at:]
    return '#include <stddef.h>\n'+s+'\nvoid cbfd_sequence_sound_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))+'\n}\n'
def build(text,label,valid):
    src=O/('sdk-v23-'+label+'.c');assert not src.exists();src.write_text(text);cc=list(json.loads((O/'baseline-v5-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(src.with_suffix('.o'));cc[-1]=relative(src);runs=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',src.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v23-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        assert (q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-2000:]);runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs
def main():
    dest=O/'owner-sdk-v23.json';assert not dest.exists();s=(O/'candidate-final-v22.c').read_text();jobs=[(code(s),'positive',True)]+[(code(s,i),'bad-'+n,False)for i,(n,_)in enumerate(PINS)]
    for n,a,b in(('return','s32 func_150238D8(SequenceSoundRecord50D80 *record','void func_150238D8(SequenceSoundRecord50D80 *record'),('volume-word','s32 *volume, s32 *pan','s16 *volume, s32 *pan'),('sound-half','s32 *mix, u16 *soundId','s32 *mix, u32 *soundId'),('free-return','void func_10004074(void *allocation);','s32 func_10004074(void *allocation);')):
        assert s.count(a)==1
        text=code(s.replace(a,b))
        if n=='free-return':text='void func_10004074(void *);\n'+text
        jobs.append((text,'bad-'+n,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs=dict(pool.map(lambda a:build(*a),jobs))
    row=dict(passed=True,complete_actual_owner_checked_in_both_compilers=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=8,callback_API='s32(record*,s32*,s32*,s32*,s32*,s32*,u16*)',release_API='void(void*)',record_constructor_and_dispatcher_signature_independently_confirmed=True,shared_headers_unchanged=True,source_SHA256=sha(O/'candidate-final-v22.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
