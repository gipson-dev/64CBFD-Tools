"""Actual SDK32 layout/type contracts with hard compiler negative controls."""
from tools.experiments.game_view_channels_150e1860_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=r'''
typedef char pin_pointer[sizeof(void*)==4?1:-1];
typedef char pin_u8[sizeof(u8)==1?1:-1];
typedef char pin_u16[sizeof(u16)==2?1:-1];
typedef char pin_s32[sizeof(s32)==4?1:-1];
typedef char pin_f32[sizeof(f32)==4?1:-1];
typedef char pin_view[sizeof(struct108)==0x9A0?1:-1];
typedef char pin_flags[__builtin_offsetof(struct108,unk84)==0x84?1:-1];
typedef char pin_dt[__builtin_offsetof(struct108,unk7B4)==0x7B4?1:-1];
typedef void Callback(struct108*);
typedef s32 Query(s32,...);
typedef void Submit(s32,s32,s32,...);
typedef void Smooth(f32*,f32,f32*,f32,f32,f32);
Callback *callback_pin=func_150E1860;
Query *query_pin=func_1509BE40;
Submit *submit_pin=func_1509BFB0;
Smooth *smooth_pin=func_150495B0;
'''

def main():
    dest=O/'owner-sdk-v18.json';assert not dest.exists()
    selected=(O/'candidate-v7-0-implicit.c').read_text();controls={}
    for name,old,new in(('pointer','sizeof(void*)==4','sizeof(void*)==8'),('u8','sizeof(u8)==1','sizeof(u8)==2'),('u16','sizeof(u16)==2','sizeof(u16)==4'),('s32','sizeof(s32)==4','sizeof(s32)==8'),('f32','sizeof(f32)==4','sizeof(f32)==8'),('view','sizeof(struct108)==0x9A0','sizeof(struct108)==0x9A4'),('flags','unk84)==0x84','unk84)==0x88'),('dt','unk7B4)==0x7B4','unk7B4)==0x7B8'),('callback','typedef void Callback(struct108*)','typedef void Callback(u32)'),('query','typedef s32 Query(s32,...)','typedef s32 Query(f32,...)'),('submit','typedef void Submit(s32,s32,s32,...)','typedef void Submit(s32,s32,f32,...)'),('smooth','typedef void Smooth(f32*,f32,f32*,f32,f32,f32)','typedef void Smooth(f32*,f64,f32*,f32,f32,f32)')):
        assert PINS.count(old)==1,old;controls[name]=PINS.replace(old,new)
    accepted=[];rejected=[]
    for opt in('-O0','-O2'):
        for name,pins in [('positive',PINS),*controls.items()]:
            tag=opt[1:]+'-'+name;path=O/('sdk-v18-'+tag+'.c');obj=path.with_suffix('.o');path.write_text(selected+pins)
            q=subprocess.run(native_command(opt)+['-c',str(path),'-o',str(obj)],cwd=R,capture_output=True,text=True);(O/('sdk-v18-'+tag+'.log')).write_text(q.stdout+q.stderr)
            if name=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),(tag,q.stderr);accepted.append(tag)
            else:assert q.returncode!=0 and q.stderr,(tag,'ineffective hard rejection');rejected.append(tag)
    row=dict(passed=True,SDK_layout_pins=8,SDK_function_type_pins=4,quiet_positive_compiles=2,wrong_layout_hard_rejects=16,wrong_API_hard_rejects=8,positive_profiles=accepted,effective_rejects=rejected,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
