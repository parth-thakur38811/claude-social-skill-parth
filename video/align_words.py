import wave,json,pocketsphinx as ps
T="""you can't lose a job that was never posted in twenty twenty two indian i t hired around six lakh freshers by twenty twenty five one lakh twenty thousand everyone blames a i but the staffing firm behind those numbers blames pressure on revenue costs and margins so is a i innocent not so fast stanford studied payroll data from millions of american workers in the jobs most exposed to a i young people have fallen nineteen percent behind those in other jobs experienced workers no such gap stanford calls it a pattern not proof but companies mostly aren't firing people they're just hiring fewer young ones no layoffs no headlines the first job just quietly disappears so would you still choose computer science"""
d=ps.Decoder(samprate=16000,loglevel='FATAL')
need={'lakh':'L AE K','freshers':'F R EH SH ER Z','layoffs':'L EY AO F S','payroll':'P EY R OW L','staffing':'S T AE F IH NG'}
for w in set(T.split()):
    if d.lookup_word(w) is None:
        print('oov',w)
        if w in need: d.add_word(w,need[w],True)
d.set_align_text(T)
a=wave.open('vo16.wav').readframes(10**9)
d.start_utt();d.process_raw(a,full_utt=True);d.end_utt()
out=[(s.word,s.start_frame/100,s.end_frame/100) for s in d.seg()]
out=[x for x in out if not x[0].startswith('<') and x[0] not in('(NULL)',)]
json.dump(out,open('align.json','w'));print(len(T.split()),len(out));print(out)
