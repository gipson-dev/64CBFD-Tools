"""Complete actual caller continuations and literal switch targets, under o32 call contracts."""
from tools.experiments.game_record_mode_registry_1511f990_match import *
from collections import deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import game_record_mode_registry_1511f990_static as st
VOL=frozenset({1,2,3,*range(4,16),24,25,31})
DIFF=VOL-{31}
layout={r['function']:r for r in __import__('csv').DictReader((B/'conker/retail_layout.us.txt').open())}
cache={}
def original(name):
    row=layout[name];entry=int(row['address'],16);end=int(row['end'],16)
    bias=0x10000000 if row['section']=='init' else ENTRY-0x14ce40
    rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[entry-bias:end-bias];assert len(blob)==end-entry
    directory=O/'additional-original-v69';directory.mkdir(exist_ok=True);file=directory/(name+'.bin')
    if file.exists():assert file.read_bytes()==blob
    else:file.write_bytes(blob)
    prior=O/('original-caller-'+name+'.bin')
    if prior.exists():assert prior.read_bytes()==blob
    return entry,struct.unpack('>%dI'%(len(blob)//4),blob)

def inputs(target):
    if target in cache:return cache[target]
    name=next((n for n,v in SYMBOLS.items()if v==target and n in layout),None);assert name,hex(target)
    entry,words=original(name)
    cfg=st.CFG(words,entry);calls={r['target']:dict(reads=[4,5,6,7,29,31],writes=sorted(VOL))for r in cfg.calls.values()}
    if name=='func_100111C8':
        # Its sole nested one-argument sound-stop helper initializes A3 to
        # the literal 2 before posting the event. Qualify that complete
        # original helper instead of overcounting all four argument GPRs.
        assert len(cfg.calls)==1
        for call in cfg.calls.values():
            nested=inputs(call['target']);calls[call['target']]=dict(reads=nested['reads'],writes=sorted(VOL))
    row=cfg.incoming_summary(calls);cache[target]=dict(name=name,entry=hex(entry),words=len(words),original_SHA256=hashlib.sha256(struct.pack('>%dI'%len(words),*words)).hexdigest(),reads=row['reads'],nested_call_contract='o32 a0-a3/SP/RA inputs, caller-saved GPR clobbers',nested_calls=len(cfg.calls));return cache[target]
def make_cfg(words,entry,switch):
    # Exact same CFG implementation, extended only for the qualified switch.
    namespace={};source=__import__('inspect').getsource(st.CFG)
    old="if f==8:assert rs==31;out=[delay(('r',i))]"
    new="if f==8:\n                        if rs==31:out=[delay(('r',i))]\n                        else:\n                            assert i in SWITCH,('Unqualified indirect jump',i,rs)\n                            out=[delay(('i',j))for j in SWITCH[i]]"
    assert source.count(old)==1;namespace.update(st.__dict__);namespace['SWITCH']=switch;exec(source.replace(old,new),namespace);return namespace['CFG'](words,entry)
def walk(cfg,start,dirty):
    todo=deque([(start,dirty)]);seen=set();calls=[]
    while todo:
        node,taint=todo.popleft()
        if(node,taint)in seen:continue
        seen.add((node,taint));kind,i,*_=node
        if kind in('i','d'):
            r,d=st.rw(cfg.words[i]);assert not r&taint,('Target return GPR consumed',hex(cfg.entry+4*i),sorted(r&taint),hex(cfg.words[i]));taint=taint-d
        elif kind=='c':
            target=cfg.calls[i]['target'];assert target is not None
            read=frozenset(inputs(target)['reads']);assert not read&taint,('Target return GPR forwarded to callee',hex(cfg.entry+4*i),inputs(target),sorted(read&taint));calls.append(hex(cfg.entry+4*i));taint=taint-VOL
        for dst in cfg.edges[node]:todo.append((dst,taint))
    return dict(reachable_CFG_states=len({n for n,t in seen}),tainted_state_partitions=len(seen),call_boundaries=sorted(set(calls)),no_return_GPR_difference_consumed=True)
def main():
    image=(B/'conker/build/conker.us.elf').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();addr=SYMBOLS['jtbl_800A3198'];pos=elf_slot_offset(image,addr,32);table=image[pos:pos+32];rom_at=rom.find(table);assert rom_at>=0 and rom.find(table,rom_at+1)<0
    targets=struct.unpack('>8I',table);rows=[]
    for name in('func_151189AC','func_15118F24','func_1511B07C'):
        entry,words=original(name);switch={}
        if name=='func_1511B07C':
            index=(0x1511b1b4-entry)//4;assert words[index]==0x01a00008 and words[index-7]==0x2d410008
            assert words[index-3:index]==(0x3c01800a,0x002d0821,0x8c2d3198)
            switch[index]=tuple((v-entry)//4 for v in targets);assert all(0<=v<len(words)for v in switch[index])
        cfg=make_cfg(words,entry,switch);i=next(i for i,r in cfg.calls.items()if r['target']==ENTRY);row=walk(cfg,('i',i+2),DIFF)
        row.update(caller=name,entry=hex(entry),words=len(words),actual_call=hex(entry+4*i),qualified_switch_targets=[hex(v)for v in targets]if switch else[]);rows.append(row)
        mutated=list(words);mutated[i+2]=0xace70000
        try:walk(make_cfg(mutated,entry,switch),('i',i+2),DIFF)
        except AssertionError:pass
        else:raise AssertionError('Injected A3 consumer was not rejected')
    row=dict(function=FN,complete_callers=rows,conservative_all_caller_saved_return_GPRs=sorted(DIFF),all_complete_caller_continuations_qualified=True,caller_o32_ABI_contract_explicit=True,FP_HILO_environment_correspondence_qualified_separately=True,first_return_GPR_consumer_controls_rejected=3,switch_table_literal_ROM_offset=hex(rom_at),switch_table_SHA256=hashlib.sha256(table).hexdigest(),callee_input_summaries=list(cache.values()),source_installed=False,matching_credit=0)
    (O/'caller-qualification-v69.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
