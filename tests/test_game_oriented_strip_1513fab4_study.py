"""Test the raw strip independently of its guarded retail build."""
from dataclasses import replace
import hashlib,json,re,struct,subprocess,unittest
from pathlib import Path
from tools.experiments import game_oriented_strip_1513fab4_candidates as c
from tools.tests import game_oriented_strip_1513fab4_oracle as g
from tools.tests import game_oriented_strip_1513fab4_native as native
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import same_functions,elf_slot_offset
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_selector_table_payload_match import diagnostic_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_projected_packet_draw import native_command

sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def reachable_words(words):
    """Overapproximate control-flow reachability, including likely annulment."""
    todo=[0];processed=set();reached=set()
    def add(i):
        if 0<=i<len(words):todo.append(i)
    while todo:
        i=todo.pop()
        if i in processed:continue
        processed.add(i);reached.add(i);w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;imm=((w&65535)^32768)-32768
        cop=op==17 and rs==8
        if op in(1,4,5,6,7,20,21,22,23)or cop:
            take=not(op in(5,21)and rs==rt);skip=not(op in(4,20)and rs==rt)
            likely=op in(20,21,22,23)or(cop and rt&2)
            if take:reached.add(i+1);add(i+1+imm)
            if skip:
                if not likely:reached.add(i+1)
                add(i+2)
        elif op==3:reached.add(i+1);add(i+2)
        elif op==0 and w&63==8:
            if rs!=31:raise ValueError('Foreign register return')
            reached.add(i+1)
        elif op==2:
            target=((w&0x3FFFFFF)<<2)|(c.ENTRY&0xF0000000);reached.add(i+1);add((target-c.ENTRY)//4)
        else:add(i+1)
    return reached

class OrientedStripStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=c.ROOT;cls.out=cls.root/c.BUILD;cls.out.mkdir(parents=True,exist_ok=True);cls.receipts={}
        names=[c.SOURCE,'conker/src/game/generated_1E58B0.c','conker/build/src/game/generated_1E58B0.c.o','conker/include/functions.h','conker/include/variables.h','conker/include/structs.h','conker/Makefile','conker/retail_word_patches.us.csv','conker/build/src/game_169510.c.o','conker/build/conker.us.elf','conker/build/conker.us.bin','conker/conker.us.bin','conker/progress.csv','graphify-out/graph.json']
        cls.protected={n:sha(cls.root/n)for n in names}
        cls.before,cls.proposed,installed=c.source_states((cls.root/c.SOURCE).read_text(encoding='utf-8'));cls.installed=installed
        cls.old,cls.old_diag=c.compile_owner(cls.root,cls.out,cls.before,'study-predecessor')
        cls.new,cls.new_diag=c.compile_owner(cls.root,cls.out,cls.proposed,'study-candidate')
        cls.text,cls.functions,cls.relocations=parse_object(cls.new);f=cls.functions[c.FUNCTION];cls.raw=cls.text[f['value']:f['value']+f['size']];cls.refs={p-f['value']:v for p,v in cls.relocations.items()if f['value']<=p<f['value']+f['size']}
        cls.words=bound_blob(cls.raw,cls.refs,g.symbols());cls.rom=(cls.root/'conker/conker.us.bin').read_bytes();cls.elf=(cls.root/'conker/build/conker.us.elf').read_bytes();cls.truth=list(struct.unpack_from('>336I',cls.rom,c.ROM))
    @classmethod
    def tearDownClass(cls):
        assert cls.protected=={n:sha(cls.root/n)for n in cls.protected},'Research changed protected production inputs'
        cls.receipts.update(source_installed=cls.installed,matching_credit=0,adoption_ready=False,production_unchanged=True,protected_input_sha256=cls.protected,original_caller_execution_qualified='caller_execution' in cls.receipts,stack_output_aliases_qualified=False,normalization_qualified='linked' in cls.receipts)
        (cls.out/'study-detail.json').write_text(json.dumps(cls.receipts,indent=2)+'\n',encoding='utf-8')
    def test_01_complete_owner_and_explicit_nonmatch_boundary(self):
        self.assertEqual(same_functions(self.old,self.new,(c.FUNCTION,)),58);self.assertEqual(alloc_pools(self.old),alloc_pools(self.new))
        def diagnostics(text):
            # IDO emits additional header diagnostics on CRLF checkouts.
            # Compare those verbatim and count owner warnings separately.
            owner = re.search(r"^cfe: Warning \d+: build/", text, re.MULTILINE)
            self.assertIsNotNone(owner)
            return text[:owner.start()], diagnostic_rows(text[owner.start():])

        headers, before = diagnostics(self.old_diag)
        new_headers, after = diagnostics(self.new_diag)
        self.assertEqual(headers, new_headers)
        self.assertFalse(after - before)
        self.assertEqual(sum((before - after).values()), 4)
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), c.RAW_SHA256)
        self.assertEqual((len(self.words), (-self.words[0]) & 65535), (c.WORDS, c.FRAME))
        self.assertNotEqual(self.words, self.truth)
        self.assertEqual(reachable_words(self.words), reachable_words(self.truth))

        def branches(words):
            for i, word in enumerate(words):
                op = word >> 26
                if op in (1, 4, 5, 6, 7, 20, 21, 22, 23) or word >> 21 == 0x228:
                    displacement = struct.unpack(">h", struct.pack(">H", word & 65535))[0]
                    yield i, op, i + 1 + displacement

        self.assertEqual(list(branches(self.words)), list(branches(self.truth)))
        expected={48:[('R_MIPS_26','func_151D5D60')],104:[('R_MIPS_26','memcpy')],128:[('R_MIPS_26','memcpy')],152:[('R_MIPS_26','func_15144B34')],444:[('R_MIPS_26','func_150AD8B0')]}
        self.assertEqual(self.refs,expected);self.assertEqual(c.source_states(self.proposed),(self.before,self.proposed,True))
        self.receipts['owner']=dict(raw_words=336,raw_frame=152,retail_words=336,retail_frame=152,bound_word_differences_plus_extent=sum(a!=b for a,b in zip(self.words,self.truth)),raw_neighbors=58,pools_fixed=True,warnings_before=sum(before.values()),warnings_after=sum(after.values()),new_warnings=0,bindings=5,raw_sha256=c.RAW_SHA256,padding_not_qualified=not self.installed)

    def test_guarded_strip(self):
        if not self.installed:
            self.skipTest("Source is still private")
        self.check_linked_strip(self.root / "conker", self.elf)

    def check_linked_strip(self, conker, elf):
        import csv
        with (conker / "retail_word_patches.us.csv").open(newline="") as stream:
            rows = [row for row in csv.reader(stream) if row[1:2] == [c.FUNCTION]]
        changes = [(4*i, x, y) for i, (x, y) in enumerate(zip(self.words, self.truth)) if x != y]
        self.assertEqual(len(changes), 220)
        self.assertEqual([tuple(int(v, 16) for v in row[2:5]) for row in rows], changes)
        for row in rows:
            self.assertEqual(row[0], "game_169510")
            self.assertEqual(row[5:7], ["-", "-"])
            self.assertNotIn(int(row[2], 16), self.refs)
        start = elf_slot_offset(elf, c.ENTRY, 4*c.WORDS)
        self.assertEqual(elf[start:start+4*c.WORDS], self.rom[c.ROM:c.ROM+4*c.WORDS])
        wrapper = (conker / "src/game/generated_1E58B0.c").read_text()
        self.assertIn("Vtx *func_151B863C(struct210 *actor, s16 view)", wrapper)
        self.assertIn("return func_1513FA70(actor, view);", wrapper)
        self.receipts["linked"] = dict(direct_words=116, guarded_words=220, retail_words=336)

    def test_02_independent_public_model_original_helpers_and_saved_roles(self):
        seen=set();count=raw_count=0
        mutations = set()
        for case in g.cases():
            initial=g.fixture(case);e=g.reference(initial,case)
            if case.private:
                control = replace(case, private=0)
                baseline = g.reference(g.fixture(control), control)
                changed = {k for k in ('observed', 'semantic_calls', 'value') if e[k] != baseline[k]}
                expected = {1: {'observed', 'semantic_calls'}, 2: {'value'}}
                self.assertEqual(changed, expected.get(case.private, {'observed'}), case)
                mutations.add(case.private)
            for label, body in [('retail', self.truth), ('raw', self.words)]:
                m=g.Oracle(body,initial,case);r=m.r[:];f=m.f[:];m.run()
                self.assertEqual((g.public(m.memory,case),m.semantic_calls,m.r[2]),(e['observed'],e['semantic_calls'],e['value']),(label,case))
                # Public vertex bytes cannot detect a stale final cursor.
                # Compare the private helper slots and vector spills.
                for off in (0x90, 0x94, 0x44, 0x74, 0x78, 0x7C, 0x50, 0x54, 0x58):
                    addr = m.home - c.FRAME + off
                    self.assertEqual([m.memory.get(addr + j) for j in range(4)],
                                     [e['memory'].get(addr + j) for j in range(4)],
                                     (label, case, hex(off)))
                self.assertEqual(m.r[16:24],r[16:24]);self.assertEqual((m.r[29],m.r[31]),(r[29],r[31]));self.assertEqual(m.f[20:],f[20:])
                if label=='retail':seen.update(m.visits)
                else:raw_count+=1
            count+=1
        missing={i for i in range(336)if c.ENTRY+i*4 not in seen};self.assertEqual(missing,{139,232})
        reachable=reachable_words(self.truth);self.assertEqual(reachable,set(range(336))-missing)
        self.assertEqual(self.truth[139],self.truth[126]);self.assertEqual(self.truth[232],self.truth[148]);self.assertEqual((self.truth[125]>>26,self.truth[125]>>16&31,self.truth[147]>>26),(17,3,20))
        for entry,off,n in((g.COPY,0x22EC0,11),(g.BACKEND,0x203210,52),(g.CROSS,0xDAD60,19),(g.GETTER,0x171FE4,13)):
            self.assertEqual(self.elf[elf_slot_offset(self.elf,entry,n*4):elf_slot_offset(self.elf,entry,n*4)+n*4],self.rom[off:off+n*4]);self.assertGreater(len(seen&set(range(entry,entry+n*4,4))),0)
        self.assertEqual((count,raw_count),(587,587))
        self.assertEqual(mutations, {1, 2, 3, 4, 5})
        self.receipts['model']=dict(retail_cases=count,raw_nonprivate_cases=raw_count-len(mutations),raw_private_cases=len(mutations),raw_cases=raw_count,frame_words_checked_per_case=9,reachable_words=334,unreachable_duplicate_indices=sorted(missing),static_CFG_and_dynamic_coverage_agree=True,literal_helper_words=95,connected_copy_backend_cross_getter=True,actor_template_aliases_and_live_reads=True,private_helper_mutations=True,callee_saved_roles=True,raw_private_fault_identity_not_claimed=True,hardware_FCSR_and_nan_payload_not_emulated=True)
    def test_cursor_writes_for_both_orders(self):
        # An intermediate cursor store can disappear without changing the
        # final frame, vertex bytes or return value. Observe the stores in order.
        class Traced(g.Oracle):
            def execute(self, word):
                super().execute(word)
                if word & 0xFFE0FFFF == 0xAFA00094 and self.r[29] == self.home - c.FRAME:
                    slot = self.r[29] + 0x94
                    self.advances.append(g.rd(self.memory, slot, 4, 'big'))

        def run(words, case):
            machine = Traced(words, g.fixture(case), case)
            machine.advances = []
            machine.run()
            return machine

        for words in (self.words, self.truth):
            stores = [i for i, w in enumerate(words) if w & 0xFFE0FFFF == 0xAFA00094]
            self.assertEqual(len(stores), 6)
            for order in (0, 1):
                case = g.Case(vertexOrder=order, success=True)
                expected = [g.output(case) + 16 * n for n in (1, 2, 3)]
                good = run(words, case)
                self.assertEqual(good.advances, expected)
                self.assertEqual(run(words, replace(case, success=False)).advances, [])
                redirected = run(words, replace(case, redirect=1))
                self.assertEqual(redirected.advances, [g.ALT + 64 + 16 * n for n in (1, 2, 3)])
                for j, index in enumerate(stores[:3] if order else stores[3:]):
                    mutant = list(words)
                    mutant[index] = 0
                    changed = run(mutant, case)
                    self.assertNotEqual(changed.advances, expected)
                    if j == 2 and order:
                        self.assertEqual(g.public(changed.memory, case), g.public(good.memory, case))
                        self.assertEqual(changed.r[2], good.r[2])
                        self.assertEqual(changed.semantic_calls, good.semantic_calls)
                        slot = changed.home - c.FRAME + 0x94
                        self.assertEqual(g.rd(changed.memory, slot, 4, 'big'), expected[1])

    def test_03_native32_typed_leaf_and_effective_controls(self):
        def run(label,body=None,opt='-O2',wrong_viewer=False):
            text=native.harness(body)
            if wrong_viewer:
                original='cameraState+view*0x9A0+0x2F8';self.assertIn(original,text);text=text.replace(original,'cameraState+0x2F8',1)
            p=self.out/(label+'.c');p.write_text(text,encoding='utf-8');exe=p.with_suffix('.elf');command=[*native_command(opt),'-mstackrealign','-fno-strict-aliasing',str(p.relative_to(self.root)),*native.LINK_FLAGS,'-o',str(exe.relative_to(self.root))]
            v=subprocess.run(command,cwd=self.root,capture_output=True,text=True);self.assertEqual((v.returncode,v.stdout,v.stderr),(0,'',''));return subprocess.run([str(exe)],timeout=20).returncode
        for opt in('-O0','-O2','-O3'):self.assertEqual(run('native'+opt,opt=opt),0)
        body=c.CANDIDATE;variants=dict(stub=body[:body.index('{')+1]+'\nreturn NULL;\n}',wrong_return=body.replace('return first;','return cursor;'),missing_flags=body.replace('cursor->v.flag = 0;','').replace('vertex->v.flag = 0;',''),wrong_normalization=body.replace('factor = width / sqrtf(length);','factor = width;'),wrong_height_scale=body.replace('scale[1]','scale[0]'),missing_order=body.replace('if (alternateOrder)','if (0)'))
        for name,changed in variants.items():self.assertNotEqual(changed,body);self.assertEqual(run('negative-'+name,changed),1,name)
        self.assertEqual(run('negative-viewer-return',wrong_viewer=True),1)
        self.assertEqual(len(native.cases()),503)
        self.receipts['native']=dict(cases_per_executable=503,optimizations=3,effective_semantic_negatives=list(variants),effective_wrong_viewer_return_control=True,distinct_viewer_records=True,typed_pointer_u8_scale_pointer_s16_leaf=True,SDK_Vtx16_pointer32=True,finite_representable_casts=True,trapping_UBSan=True,round_to_nearest_no_FTZ_DAZ=True,actual_renderer_chain_not_yet_executed=True)
    def test_04_complete_original_caller_inventory_without_adoption_credit(self):
        opcode=0x0C000000|((c.ENTRY>>2)&0x3FFFFFF);calls=[];pointers=[]
        for i,(word,)in enumerate(struct.iter_unpack('>I',self.rom)):
            if word==opcode:calls.append(i*4)
            if c.ENTRY<=word<c.ENTRY+336*4:pointers.append(i*4)
        self.assertEqual((calls,pointers),([0x16CF08,0x16CF4C,0x1EB9F0],[]))
        for entry,off,n in((0x1513FA2C,0x16CEDC,17),(0x1513FA70,0x16CF20,17),(0x151B863C,0x1E5AEC,11),(0x151BE4B8,0x1EB968,40)):
            p=elf_slot_offset(self.elf,entry,n*4);self.assertEqual(self.elf[p:p+n*4],self.rom[off:off+n*4])
        for slot,entry in((25,0x151B863C),(27,0x1513FA2C),(28,0x1513FA70),(29,0x151BE4B8)):self.assertEqual(struct.unpack_from('>I',self.rom,0x22E8DC+slot*4)[0],entry)
        self.assertEqual(struct.unpack_from('>I',self.rom,0x22E978)[0],0xE7000000)
        self.receipts['caller_inventory']=dict(direct_callers=3,entry_or_interior_pointers=0,caller_words_literal_exact=85,renderer_slots=[25,27,28,29],pointer_return_declaration_repairs_still_private=not self.installed)

    def test_05_original_direct_callers(self):
        # The conditional caller can dispatch cleanup instead of drawing.
        # Model only its ABI here, leaving the cleanup implementation outside scope.
        cleanup = 0x1516972C

        class Caller(g.Oracle):
            def record_call(self, target):
                if target == 0x1513FA70:
                    self.semantic_calls.append((target, tuple(self.r[4:6])))
                    return
                if target != cleanup:
                    return super().record_call(target)
                self.semantic_calls.append((target, (self.r[4],)))

            def hook(self, target):
                if target != cleanup:
                    return super().hook(target)
                self.r[2] = 0xBADCA11

        for name, offset in (('func_1513FA2C', 0x16CEDC), ('func_1513FA70', 0x16CF20)):
            info = self.functions[name]
            start = info['value']
            self.assertEqual(info['size'], 68)
            refs = {p - start: v for p, v in self.relocations.items() if start <= p < start + 68}
            self.assertEqual(refs, {44: [('R_MIPS_26', c.FUNCTION)]})
            compiled = bound_blob(self.text[start:start + 68], refs, {c.FUNCTION: g.ENTRY})
            self.assertEqual(list(compiled), list(struct.unpack_from('>17I', self.rom, offset)))

        total = 0
        for entry, offset, size in ((0x1513FA2C, 0x16CEDC, 17),
                                    (0x1513FA70, 0x16CF20, 17),
                                    (0x151B863C, 0x1E5AEC, 11),
                                    (0x151BE4B8, 0x1EB968, 40)):
            wrapper = struct.unpack_from(f'>{size}I', self.rom, offset)
            conditional = entry == 0x151BE4B8
            forward = entry == 0x151B863C
            order = int(forward or entry == 0x1513FA70)
            paths = ['draw', 'disabled', 'different', 'empty'] if conditional else ['draw']
            seen = [set(), set()]
            for path in paths:
                for view in (0, 3, -1):
                    for success, fresh, page in ((0, 1, 0), (1, 0, 1), (1, 1, 0)):
                        case = g.Case(view=view, vertexOrder=order, success=success,
                                      fresh=fresh, page=page, connected=29,
                                      widthFactor=g.bits(-1.5 if conditional else 1.0),
                                      heightFactor=g.bits(0.75 if conditional else 1.0))
                        initial = g.fixture(case)
                        if conditional:
                            fields = ((0x110, g.ACTOR + 0x180, 4), (0x114, 8, 1),
                                      (0x1BB, 9 if path == 'different' else 8, 1),
                                      (0x180, int(path != 'empty'), 4),
                                      (0x168, int(path != 'disabled'), 1),
                                      (0x150, g.bits(-3.), 4), (0x154, g.bits(1.5), 4),
                                      (0x164, g.bits(0.5), 4))
                            for off, value, width in fields:
                                g.wr(initial, g.ACTOR + off, value, width, 'big')
                        home = g.STACK + case.phase - (56 if forward else 48 if conditional else 32)
                        expected = g.reference(initial, case, home=home) if path == 'draw' else None
                        for index, words in enumerate((self.truth, self.words)):
                            code = {g.ENTRY + i * 4: word for i, word in enumerate(words)}
                            if forward:
                                inner = struct.unpack_from('>17I', self.rom, 0x16CF20)
                                code.update({0x1513FA70 + i * 4: w for i, w in enumerate(inner)})
                            args = (g.ACTOR, 0xABCD0000 | (view & 0xFFFF), 0, 0)
                            m = Caller(wrapper, initial, case, entry=entry, arguments=args, connected=code)
                            before, fp = m.r[:], m.f[:]
                            m.run()
                            seen[index].update(m.visits)
                            self.assertEqual(m.r[16:24], before[16:24])
                            self.assertEqual(m.f[20:], fp[20:])
                            self.assertEqual((m.r[29], m.r[31]), (before[29], before[31]))
                            if expected:
                                scale = home + (32 if conditional else 24)
                                if forward:
                                    self.assertEqual(m.semantic_calls[0], (0x1513FA70, (g.ACTOR, g.u32(view))))
                                self.assertEqual(m.semantic_calls[int(forward)], (g.ENTRY, (g.ACTOR, order, scale, g.u32(view))))
                                self.assertEqual([g.rd(m.memory, scale + i, 4, 'big') for i in (0, 4)],
                                                 [case.widthFactor, case.heightFactor])
                                self.assertEqual(m.semantic_calls[1 + int(forward):], expected['semantic_calls'])
                                self.assertEqual(m.r[2], expected['value'])
                                self.assertEqual(g.public(m.memory, case), expected['observed'])
                            else:
                                calls = [] if path == 'disabled' else [(cleanup, (g.ACTOR,))]
                                self.assertEqual(m.semantic_calls, calls)
                                self.assertEqual(m.r[2], 0)
                                self.assertEqual(g.public(m.memory, case), g.public(initial, case))
                            total += 1
            for visits in seen:
                missing = [i for i in range(size) if entry + 4 * i not in visits]
                # The branch-likely instructions duplicate the following loads.
                self.assertEqual(missing, [19, 25] if conditional else [])
                if conditional:
                    self.assertEqual((wrapper[19], wrapper[25]), (wrapper[14], wrapper[22]))
        self.assertEqual(total, 126)
        self.receipts['caller_execution'] = dict(original_direct_callers=3, forwarding_callers=1, executions=total,
                                                 repaired_wrapper_words_exact=34,
                                                 cleanup_body_executed=False, indirect_dispatch_executed=False)

if __name__=='__main__':unittest.main()
