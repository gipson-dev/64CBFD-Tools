from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Check complete semantic input identity and allocation/schedule instruction inventory."""
import collections,json,struct
from tools.experiments import game_record_actor_spawn_150130b4_compile as m
O=m.O;FN=m.FN

def inventory(data,refs):
    result=collections.Counter()
    for i,w in enumerate(struct.unpack('>'+str(len(data)//4)+'I',data)):
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63
        role=lambda r:r if r in (0,29,31) else 'allocated'
        reloc=tuple(refs.get(i*4,()))
        reloc=tuple((k,'jtbl_800965E4_game' if n=='.rodata' else n)for k,n in reloc)
        if w==0:s=('nop',)
        elif op==0:s=(op,fn,role(rs),role(rt),role(rd),w>>6&31)
        elif op==17:
            s=(op,rs,fn)if rs in(16,20)else(op,rs)
        elif op in(1,4,5,6,7,20,21,22,23):s=(op,role(rs),rt if op==1 else role(rt),'branch')
        elif op in(2,3):s=(op,'jump',reloc)
        elif op in(49,57):s=(op,role(rs),'FPR',0 if reloc else w&65535,reloc)
        else:s=(op,role(rs),role(rt),0 if reloc else w&65535,reloc)
        result[s]+=1
    return result
