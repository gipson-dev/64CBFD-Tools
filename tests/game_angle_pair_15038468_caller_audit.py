"""Pin complete original callers and classify V0/F0 use before overwrite."""
from collections import deque
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import hashlib,json,re,struct
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';ENTRY=0x15038468
def main():
    target_packet.prepare()
    asm=(B/'conker/asm/64120.s').read_text();rom=(R/'conker/conker.us.bin').read_bytes();inst=struct.pack('>I',0x0d40e11a)
    sites=[m.start()for m in re.finditer(re.escape(inst),rom)if m.start()%4==0]
    expected=[0x64cc4,0x66020,0x662c4,0x664a4];assert sites==expected,sites
    parents={}
    for name,count in [('func_15037698',122),('func_15038620',1293)]:
        a=asm.index('glabel '+name+'\n');z=asm.index('endlabel '+name,a)+len('endlabel '+name);text=asm[a:z]+'\n'
        rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]+) \*/',text)
        assert len(rows)==count
        code={int(pc,16):int(w,16)for _,pc,w in rows}
        for off,pc,w in rows:assert struct.unpack_from('>I',rom,int(off,16))[0]==int(w,16)
        (O/(name+'-original.s')).write_text(text);(O/(name+'-original.bin')).write_bytes(b''.join(struct.pack('>I',v)for v in code.values()))
        parents[name]=code
    def access(w,channel):
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        gr=set();gw=set();fr=set();fw=set()
        if w==0:return False,False
        if op==0:
            if fn in(0,2,3):gr.add(rt);gw.add(rd)
            elif fn in(4,6,7,32,33,34,35,36,37,38,39,42,43):gr.update((rs,rt));gw.add(rd)
            elif fn in(8,9):gr.add(rs);gw.update((rd,)if fn==9 else())
            elif fn in(16,18):gw.add(rd)
            elif fn in(17,19):gr.add(rs)
            elif fn in(24,25,26,27):gr.update((rs,rt))
            else:raise AssertionError(('Unclassified R instruction',hex(w)))
        elif op in(1,4,5,6,7,20,21,22,23):gr.add(rs);gr.update((rt,)if op in(4,5,20,21)else())
        elif op in(8,9,10,11,12,13,14):gr.add(rs);gw.add(rt)
        elif op==15:gw.add(rt)
        elif op in(32,33,34,35,36,37,38):
            gr.add(rs);gw.add(rt)
            if op in(34,38):gr.add(rt) # LWL/LWR merge the incoming destination.
        elif op in(40,41,42,43,46):gr.update((rs,rt))
        elif op in(49,53):gr.add(rs);fw.update((rt,rt+1)if op==53 else(rt,))
        elif op in(57,61):gr.add(rs);fr.update((rt,rt+1)if op==61 else(rt,))
        elif op in(2,3):gw.update((31,)if op==3 else())
        elif op==17:
            if rs==0:fr.add(rd);gw.add(rt)
            elif rs==2:gw.add(rt)
            elif rs==4:gr.add(rt);fw.add(rd)
            elif rs==6:gr.add(rt)
            elif rs==8:pass
            elif rs in(16,17,20,21):
                fr.add(rd)
                if fn in(0,1,2,3)or fn>=48:fr.add(rt)
                if fn<48:fw.add(fd)
            else:raise AssertionError(('Unclassified COP1 instruction',hex(w)))
        else:raise AssertionError(('Unclassified instruction',hex(w)))
        return(2 in gr,2 in gw)if channel=='V0'else(0 in fr,0 in fw)
    def classify(code,start,channel):
        pending=deque([start]);seen=set();reads=[];defs=[];kills=[];forward=[];unresolved=[]
        def check(pc):
            r,w=access(code[pc],channel)
            if r:reads.append(hex(pc));return True
            if w:defs.append(hex(pc));return True
            return False
        while pending:
            pc=pending.popleft()
            if pc in seen:continue
            seen.add(pc)
            if pc not in code:unresolved.append(hex(pc));continue
            if check(pc):continue
            w=code[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3 or(op==0 and w&63==9):
                if not check(pc+4):kills.append(hex(pc))
            elif op==0 and w&63==8:
                if not check(pc+4):(forward if rs==31 else unresolved).append(hex(pc))
            elif op==2:
                if not check(pc+4):pending.append(((pc+4)&0xf0000000)|((w&0x3ffffff)<<2))
            elif op in(1,4,5,6,7,20,21,22,23)or(op==17 and rs==8):
                target=pc+4+4*(((w&65535)^32768)-32768)
                likely=op in(20,21,22,23)or(op==17 and bool(rt&2))
                if likely:
                    if not check(pc+4):pending.append(target)
                    pending.append(pc+8)
                elif not check(pc+4):
                    pending.append(target)
                    if not(op==4 and rs==rt):pending.append(pc+8)
            else:pending.append(pc+4)
        return dict(channel=channel,first_reads=sorted(set(reads)),first_definitions=sorted(set(defs)),overwritten_at_calls=sorted(set(kills)),forwarded_at_parent_returns=sorted(set(forward)),unresolved_targets=sorted(set(unresolved)),visited_words=len(seen))
    rows=[]
    for site in sites:
        pc=site+0x14fd2b50;name=next(n for n,code in parents.items()if pc in code);code=parents[name]
        assert code[pc]==0x0d40e11a
        evidence={ch:classify(code,pc+8,ch)for ch in('V0','F0')}
        assert all(not v['first_reads'] and not v['forwarded_at_parent_returns'] and not v['unresolved_targets']for v in evidence.values())
        rows.append(dict(parent=name,call_ROM=hex(site),call_VA=hex(pc),delay_word=hex(code[pc+4]),return_channels=evidence))
    q=dict(aligned_original_ROM_JAL_sites=sites,complete_original_parents=[dict(function=n,words=len(c))for n,c in parents.items()],calls=rows,historical_return_spelling_unproven=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'caller-audit.json').write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q,indent=2),flush=True)

if __name__=='__main__':main()
