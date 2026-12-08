"""Qualify complete original caller interfaces and typed direct service boundaries."""
from pathlib import Path
import csv,hashlib,json,re,struct,subprocess,sys
from tools.experiments.game_actor_placement_15085430_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
ENTRY=0x15085430;VOLATILE={1,2,3,*range(4,16),24,25,31};FPVOL=set(range(20))
ARITY={ENTRY:3,0x15084D70:11,0x1506AD30:3,0x1507C3E0:4,0x1505D6F0:2,0x15005818:3,0x15169040:2,0x15169070:4,
 0x100226F0:2,0x151239CC:2,0x15124B18:1,0x15124AB4:1,0x15125394:1,0x1512D66C:1,0x151298C0:2,
 0x1512D6F0:1,0x15125924:1,0x15005A60:2,0x150859AC:2,0x150ADA20:0,0x15085710:2,0x15060F28:2,
 0x15082A44:5,0x15181DC8:1,0x1517EE40:6,0x1507D158:5,0x15088D58:1,0x150054C4:4}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def words(path):
    data=path.read_bytes();return struct.unpack('>'+str(len(data)//4)+'I',data)
def contracts(cfg):
    out={}
    for call in cfg.calls.values():
        t=call['target'];assert t in ARITY,('Unqualified boundary',hex(t)if t else None)
        out[t]=dict(reads=sorted(SAVED|set(range(4,4+min(ARITY[t],4)))|{31}),writes=sorted(VOLATILE))
    return out
def analyze(cfg):
    gp=contracts(cfg);summary=cfg.incoming_summary(gp);fp,fpp=fp_liveness(cfg,{t:(set(),FPVOL)for t in gp})
    return dict(incoming_GP=sorted(set(summary['reads'])-set(SAVED)-{31}),incoming_FP=sorted(fp[cfg.start]&FPVOL),
      words=len(cfg.words),states=len(cfg.edges),reachable_words=len(summary['reachable_words']),
      GP_fixed_point_passes=summary['fixed_point_passes'],FP_fixed_point_passes=fpp),gp
def main():
    dest=O/'interfaces-v4.json';assert not dest.exists()
    # The public context verifies the immutable inputs before creating this run.
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];rom=(R/'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    inv=json.loads((O/'inventory-v1.json').read_bytes());root=CFG(words(O/'original-target.bin'),ENTRY);summary,gp=analyze(root)
    assert summary['incoming_GP']==[4,5,6]and not summary['incoming_FP']and len(root.calls)==6
    assert root.words[4]==0xAFA60088 and root.words[171:173]==(0x0D401606,0x27A6006C)
    parents=[]
    for row in inv['direct_call_sites']:
        p=O/'inventory-v1'/(row['function']+'.bin');ws=words(p);entry=int(inv['captured_windows'][row['function']]['entry'],0);cfg=CFG(ws,entry)
        info,calls=analyze(cfg);site=(int(row['call_VA'],0)-entry)//4;assert cfg.calls[site]['target']==ENTRY
        live,passes=cfg.liveness(calls);fp,fpp=fp_liveness(cfg,{t:(set(),FPVOL)for t in calls});post=('i',site+2)
        assert not live[post]&(VOLATILE-{31})and not fp[post]&FPVOL,(row['function'],sorted(live[post]),sorted(fp[post]))
        if row['function']=='func_150054C4':
            assert ws[site+1]==0x8FA50034 and ws[site-3]==0x8E2403D0 and ws[site-2]==0x00003025
            args=['record.actor (+0x3D0)','full32 mode from parentSP+0x34 in delay','zero']
        elif row['function']=='func_1507D1D8':
            assert ws[site+1]==0x00003025
            args=['parent actor S0','signed mode byte parentSP+0x3F','zero in delay']
        else:
            assert row['function']=='func_15172D28'and ws[site-1]==0x24060001 and ws[site+1]==0xAFA40018
            args=['incoming actor GP4','incoming full32 mode GP5','one']
        parents.append(dict(function=row['function'],entry=hex(entry),words=len(ws),frame=65536-(ws[0]&65535),
          site_index=site,call_VA=row['call_VA'],delay_word=hex(ws[site+1]),arguments=args,
          post_live_GP=sorted(live[post]),post_live_FP=sorted(fp[post]),all_volatile_returns_dead=True,
          GP_liveness_passes=passes,FP_liveness_passes=fpp))
    packet=CFG(words(O/'inventory-v1/func_15169040.bin'),0x15169040);packetinfo,_=analyze(packet)
    assert packetinfo['incoming_GP']==[4,5]and not packetinfo['incoming_FP']and len(packet.words)==12
    assert packet.words[4]==0x30A700FF and packet.words[7]==0x24050068
    source=(B/'conker/src/game_1944C0.c').read_text();assert re.search(r'void func_15169040\(s32 arg0, u8 arg1\)',source)
    # The shared code already names this a void dispatcher. Its returned GP/FP
    # state is unobserved at every root call; do not invent a return value.
    placement=words(O/'inventory-v1/func_15084D70.bin')
    assert placement[0]==0x27BDFF68 and 0x8FA400C0 in placement and 0xAC800000 in placement
    declared=(B/'conker/src/game_A9D90.c').read_text()
    assert 's32 func_15084D70(s32, s32, s32, s16 *, f32 *, u8 *, u8 *, s32 *, s32 *, s32, s32 *);'in declared
    result=dict(passed=True,function='func_15085430',root=summary,API='void(struct127 *,s32 setupMode,s32 flag)',
      flag_home='entrySP+8',parent_interfaces=parents,complete_packet_wrapper=packetinfo,
      packet_signature='void(s32 payloadAddress,u8 opcode)',packet_forwarding='15169070(0,0x68,payload,opcode&255)',
      placement_signature='s32(s32,s32,s32,s16 *,f32 *,u8 *,u8 *,s32 *,s32 *,s32,s32 *)',
      placement_argument10_nullable_word_output=True,placement_argument9_full32_flag=True,
      actor_update_signature='f32(struct127 *,f32 frame,s32 mode)',actor_update_inputs='GP4 pointer,GP5 float800 bits,GP6 one',
      link_update_signature='void(struct127 *,u16 *,u16 *,u16 *)',view_update_signature='void(struct108 *,struct127 *,three-f32 vector *)',
      existing_C_declaration_companions=['conker/src/game_32740.c','conker/src/game/generated_1A0100.c'],
      dependent_owner_raw_padded_and_section_audits_required=True,opaque_service_semantics_explicit=True,
      source_installed=False,candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
