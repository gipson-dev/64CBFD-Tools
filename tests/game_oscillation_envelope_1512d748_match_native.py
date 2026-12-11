"""SDK32 freestanding C checks with ordinary effective negative controls."""
from tools.tests.game_oscillation_envelope_1512d748_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def prepare():
    cases=list(corpus());lookup={}
    for c in cases:
        assert c.index>=0
        if c.index in lookup:assert lookup[c.index]==c.preset
        lookup[c.index]=c.preset
    entries=['{'+','.join(map(str,lookup.get(i,(0,)*10)))+'}'for i in range(max(lookup)+1)]
    s=SELECTED.read_text();head=s[:s.index('void func_1512D6F0(')]+'\n#include "functions.h"\n';root=definition(s,FN)
    rows=[]
    for c in cases:
        m=reference(c,fixture(c));p=TABLE+c.slot*104;words=[read(m,p+4*i)for i in range(26)]
        rows.append('{%d,%d,0x%Xu,%d,%d,{'%(c.index,c.slot,U(c.mode),c.gate,c.seed)+','.join('0x%Xu'%v for v in words)+'}}')
    data='const u8 D_800895D0[][10]={\n'+',\n'.join(entries)+'\n};\nD_800DC2C0Record D_800DC2C0[256];\n'
    data+='struct TestCase{s32 index;u32 slot,mode,gate,seed,words[26];};\nstatic const struct TestCase cases[]={\n'+',\n'.join(rows)+'\n};\n'
    harness=r'''
static struct108 view;static struct127 owner;
static u8 oldView[sizeof(view)],oldOwner[sizeof(owner)];
static void fill(void*p,u32 n,u32 seed,u32 offset){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)((i+offset)*13+seed*19+165);}
static u32 get32(const void*p){const u8*b=p;return(u32)b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static s32 isNaN(u32 v){return(v&0x7f800000u)==0x7f800000u&&(v&0x7fffffu)!=0;}
static s32 run(void){u32 n,i,j,word,want,seenNaNs=0;const struct TestCase*c;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];fill(&view,sizeof(view),c->seed,0);fill(&owner,sizeof(owner),c->seed,0);
  view.unk23D=(u8)c->slot;view.unk3D4=&owner;owner.unk120=(u8)c->gate;
  for(i=0;i<sizeof(view);i++)oldView[i]=((u8*)&view)[i];for(i=0;i<sizeof(owner);i++)oldOwner[i]=((u8*)&owner)[i];
  for(i=0;i<256;i++)fill(&D_800DC2C0[i],104,c->seed,32u);
  func_1512D748(&view,c->index,(s32)c->mode);
  for(i=0;i<26;i++){
   word=get32((u8*)&D_800DC2C0[c->slot]+4*i);want=c->words[i];
   if(c->gate||(i>=21&&i<=24))want=(want>>24)|((want>>8)&0xff00u)|((want<<8)&0xff0000u)|(want<<24);
   if((i==16||i==17||i==19)&&isNaN(want)){if(!isNaN(word))return 11;seenNaNs++;}
   else if(word!=want)return 11;
  }
  for(i=0;i<256;i++)if(i!=c->slot)for(j=0;j<104;j++)if(((u8*)&D_800DC2C0[i])[j]!=(u8)((j+32u)*13+c->seed*19+165))return 12;
  for(i=0;i<sizeof(view);i++)if(((u8*)&view)[i]!=oldView[i])return 13;
  for(i=0;i<sizeof(owner);i++)if(((u8*)&owner)[i]!=oldOwner[i])return 14;
 }
 if(seenNaNs==0)return 15;return 0;
}
void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return head,root,data+harness,len(cases)

def build_run(head,root,support,label,opt):
    p=O/(label+'.c');exe=O/(label+'.bin');assert not p.exists()and not exe.exists();p.write_text(head+'\n'+root+'\n'+support)
    args=native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-o',str(exe),str(p)]
    q=subprocess.run(args,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit=q.returncode,executable_SHA256=sha(exe),source_SHA256=sha(p))

def main():
    dest=O/'native-v65.json';assert not dest.exists()and json.loads((O/'guest-v60.json').read_bytes())['passed']
    head,root,support,count=prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,root,support,'native-v65-'+opt[1:],opt);assert row['exit']==0,row;profiles.append(row);print(json.dumps(dict(stage='native_positive',cases=count,**row)),flush=True)
    controls={
      'inverted_gate':root.replace('->unk120 == 0','->unk120 != 0'),
      'signed_preset_byte':root.replace('(f32)(u32)preset[0]','(f32)(s8)preset[0]'),
      'truncated_preset_index':root.replace('D_800895D0[presetIndex]','D_800895D0[(u8)presetIndex]'),
      'wrong_mode':root.replace('record->mode = mode;','record->mode = 0;'),
      'wrong_record':root.replace('D_800DC2C0[actor->unk23D]','D_800DC2C0[0]'),
      'decay_addition':root.replace('(peak - sustain[0])','(peak + sustain[0])'),
      'release_subtraction':root.replace('release + holdEnd','release - holdEnd'),
      'wrong_active_state':root.replace('record->unk50 = 0;','record->unk50 = 1;'),
      'wrong_release_divisor':root.replace('sustain[0] / release','sustain[0] / attack')}
    negatives=[]
    for label,body in controls.items():
        assert body!=root;row=build_run(head,body,support,'native-v65-bad-'+label,'-O2');assert row['exit']==11,(label,row);negatives.append(dict(control=label,**row))
    result=dict(passed=True,cases_per_profile=count,profiles=profiles,effective_defined_C_negative_controls=len(negatives),negative_controls=negatives,strict_aliasing_LTO_and_UBSan_trap=True,actual_SDK_struct108_and_struct127=True,allocated256record_test_storage_does_not_claim_retail_extent=True,immutable_unsigned_preset_table_and_large_indices=True,all_other_records_view_owner_preserved=True,untouched_canary_word_endian_conversion_checked=True,native_zero_division_Inf_sign_and_NaN_class_checked=True,NaN_payload_sign_and_hardware_FCSR_not_claimed=True,ordinary_failure_exit11_required_no_signal_credit=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('profiles','negative_controls')}),flush=True)
if __name__=='__main__':main()
