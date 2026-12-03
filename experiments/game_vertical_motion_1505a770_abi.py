"""Follow every original caller's returned V0/F0/FCC until overwrite/call/return."""
import json,struct
from tools.experiments import game_vertical_motion_1505a770_compile as q
def effects(w):
    op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63;fd=w>>6&31
    gr=set();gw=set();fr=set();fw=set();fcc_read=False;fcc_write=False
    if not w:return gr,gw,fr,fw,fcc_read,fcc_write
    if op==0:
        if fn in (0,2,3):gr={rt};gw={rd}
        elif fn in (16,18):gw={rd}
        elif fn in (17,19):gr={rs}
        elif fn in (8,9):gr={rs};gw={rd} if fn==9 else set()
        elif fn in (24,25,26,27):gr={rs,rt}
        else:gr={rs,rt};gw={rd}
    elif op in (2,3):gw={31} if op==3 else set()
    elif op in (1,4,5,6,7,20,21,22,23):gr={rs,rt} if op in (4,5,20,21) else {rs}
    elif op==15:gw={rt}
    elif op==17:
        if rs==0:fr={rd};gw={rt}
        elif rs==2:gw={rt};fcc_read=rd==31
        elif rs==4:gr={rt};fw={rd}
        elif rs==6:gr={rt};fcc_write=rd==31
        elif rs==8:fcc_read=True
        else:
            assert rs in (16,17,20,21),(hex(w),rs)
            fr={rd,rt} if fn in (0,1,2,3) or fn>=48 else {rd}
            if fn>=48:fcc_write=True
            else:fw={fd}
    elif op in (49,53):gr={rs};fw={rt}
    elif op in (57,61):gr={rs};fr={rt}
    elif op in (40,41,42,43,46):gr={rs,rt}
    elif op in (32,33,34,35,36,37,38):gr={rs};gw={rt}
    else:assert op in (8,9,10,11,12,13,14),(hex(w),op);gr={rs};gw={rt}
    return gr,gw,fr,fw,fcc_read,fcc_write
def one(row,initial=(True,True,True)):
    entry=int(row['entry'],16);end=int(row['end'],16);words=struct.unpack('>'+str((end-entry)//4)+'I',(q.O/('original-caller-'+row['function']+'.bin')).read_bytes());code=dict(zip(range(entry,end,4),words))
    start=int(row['call_VA'],16)+8;work=[(start,*initial)];seen=set();reads=[];returns=[];calls=[];visited=set()
    def apply(pc,state):
        gr,gw,fr,fw,cr,cw=effects(code[pc]);v,f,c=state
        if v and 2 in gr:reads.append((hex(pc),'V0'))
        if f and 0 in fr:reads.append((hex(pc),'F0'))
        if c and cr:reads.append((hex(pc),'FCC'))
        return v and 2 not in gw,f and 0 not in fw,c and not cw
    while work:
        pc,v,f,c=work.pop();key=(pc,v,f,c)
        if key in seen:continue
        seen.add(key);assert pc in code,('Caller left owned span',row['function'],hex(pc));visited.add(pc);state=apply(pc,(v,f,c));w=code[pc];op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63
        if op==3 or op==0 and fn==9:
            apply(pc+4,state);calls.append(hex(pc));continue
        if op==0 and fn==8:
            final=apply(pc+4,state);returns.append(dict(pc=hex(pc),unconsumed_V0=final[0],unconsumed_F0=final[1],unconsumed_FCC=final[2]));continue
        if op==2:
            target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2);work.append((target,*apply(pc+4,state)));continue
        conditional=op in (1,4,5,6,7,20,21,22,23) or op==17 and rs==8
        if conditional:
            target=pc+4+((((w&65535)^32768)-32768)*4);likely=op in (20,21,22,23) or op==1 and bool(rt&2) or op==17 and bool(rt&2)
            delayed=apply(pc+4,state);work.append((target,*delayed));work.append((pc+8,*(state if likely else delayed)))
        else:work.append((pc+4,*state))
        assert len(seen)<20000
    assert not reads,(row['function'],reads)
    return dict(function=row['function'],post_return_CFG_states=len(seen),next_calls=sorted(set(calls)),return_exits=returns,returned_V0_F0_FCC_explicit_reads=reads)
def main():
    rows=json.loads((q.O/'original-callers.json').read_bytes());assert len(rows)==7
    results=[one(r) for r in rows]
    forwarded=[r['function'] for r in results if any(x['unconsumed_F0'] for x in r['return_exits'])]
    forwarded_results=[]
    if forwarded:
        rom=(q.R/'conker/conker.us.bin').read_bytes();words=list(struct.unpack('>'+str(len(rom)//4)+'I',rom[:len(rom)//4*4]));pending=[]
        for name in forwarded:
            row=next(r for r in rows if r['function']==name);entry=int(row['entry'],16);jal=0x0c000000|((entry>>2)&0x3ffffff)
            pending.append(dict(function=name,JAL_prepared=[hex(i*4) for i,w in enumerate(words) if w==jal],aligned_literals=[hex(i*4) for i,w in enumerate(words) if w==entry]))
        assert forwarded==['func_15052260'] and pending[0]['JAL_prepared']==['0x7b3ec'] and pending[0]['aligned_literals']==[]
        entry=int(next(r for r in rows if r['function']=='func_15052260')['entry'],16)
        assert not [i for i,w in enumerate(words) if w==0x08000000|((entry>>2)&0x3ffffff)]
        grand=dict(next(r for r in rows if r['function']=='func_1504CB98'))
        grand.update(call_prepared='0x7b3ec',call_VA=hex(0x15000000+0x7b3ec-0x2d4b0))
        result=one(grand,(True,True,False));assert not result['return_exits']
        forwarded_results.append(dict(through='func_15052260',sole_parent='func_1504CB98',**result))
    # The target's no-substep path does not define V0 at all. An unconsumed
    # integer scratch carrier at a void caller's exit is not a defined result.
    raw,_=q.payload(q.O/'original-target.o',q.FN);ws=struct.unpack('>143I',raw)
    assert all(not (2 in effects(w)[1]) for w in ws[120:])
    return q.report('actual-ABI-screen',dict(function=q.FN,signature='void(struct127 *)',retail_frame=0,seven_direct_callers=True,return_F0_not_consumed_after_forwarding_helper=True,return_V0_FCC_not_explicitly_consumed=True,V0_undefined_on_fallback_path=True,no_prepared_aligned_literal_pointers=True,callers=results,forwarding_helper_closed=forwarded_results,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
