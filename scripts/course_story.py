"""Build the speech atlas presentation and its narrated video."""
from __future__ import annotations
import hashlib, html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; SITE=ROOT/"site"; KIT=SITE/"kit"; P=SITE/"presentation"; V=SITE/"video"; sys.path.insert(0,str(KIT))
import components as C
BRAND="Speech research atlas"; DECK="speech-research-atlas-slides"; VIDEO="speech-research-atlas-story"

def slides():
    specs=[
      ("cover","How does speech become useful?","title","This is a plain-language map of speech research. It follows sound from a moving body, through a noisy room, into words, meaning, and a decision.",dict(eyebrow="Speech research atlas",h1=("From sound", "to a useful answer"),lead="Keep the signal, the speaker, the listener, and the consequence in view.",cards=[{"label":"Themes","value":"8","note":"big questions"},{"label":"Parts","value":"34","note":"smaller questions"},{"label":"Sources","value":"papers","note":"records keep limits"},{"label":"Rule","value":"trace","note":"claim to source"}])),
      ("map","Eight questions organize the atlas.","number","The atlas uses eight themes. Each theme starts with an everyday question. It then names the physical or statistical mechanism, the paper evidence, and the boundary of the claim.",dict(eyebrow="The map",h1=("Eight questions", "follow one signal"),value="8",label="Themes",text="Sound and rooms, listening, words, meaning, speech generation, people, languages, and consequences.",cards=[{"label":"Parts","value":"34","note":"subthemes"},{"label":"Paper layer","value":"separate","note":"what was read"},{"label":"Evidence","value":"bounded","note":"limits stay visible"}])),
      ("signal","A recording is not the speaker.","compare","A microphone records pressure changes. The recording also contains room reflections, background sound, codec changes, and microphone delay. A speech system must decide which variation belongs to the message and which belongs to the path.",dict(eyebrow="Theme 1",h1=("Signal first:", "what reached the microphone?"),left={"label":"Source", "value":"voice", "points":["Vocal motion", "Timing and pitch", "Speaker identity"],"note":"What produced the sound."},right={"label":"Recording", "value":"mixture", "points":["Room and noise", "Microphone path", "Codec and delay"],"note":"What the sensor received."},band=("The boundary","A clean transcript does not prove a clean recording."))),
      ("words","Recognition needs more than sound matching.","quote","The system must map a changing waveform to words. It uses short frames, a learned representation, and a decoding rule. Errors can come from sound, language context, or the choice between plausible word sequences.",dict(eyebrow="Theme 3",h1=("Sound becomes", "a sequence of words"),text=("Measure the signal.","Then test the decision."),who="A teaching summary, not a quoted paper result")),
      ("meaning","Words do not settle intent.","number","A transcript can be correct while the system still misunderstands the request. Meaning depends on context, turn timing, speaker goals, and what action follows.",dict(eyebrow="Theme 4",h1=("Recognition is not", "understanding"),value="2",label="Questions to keep apart",text="What words were said? What did the speaker mean here?",cards=[{"label":"Text","value":"content","note":"the words"},{"label":"Context","value":"intent","note":"the use now","key":True},{"label":"Action","value":"risk","note":"what follows"}])),
      ("generation","Speech generation has two tests.","compare","A generated voice must say the requested content and sound like the intended voice. Naturalness, intelligibility, identity, speed, and control can move in different directions.",dict(eyebrow="Theme 5",h1=("A voice must say", "the right thing"),left={"label":"Content", "value":"words", "points":["Transcript match", "Pronunciation", "Timing"],"note":"Did it say the request?"},right={"label":"Delivery", "value":"voice", "points":["Naturalness", "Identity", "Control"],"note":"Did it sound as intended?"},band=("The boundary","One score cannot stand for every listener and every use."))),
      ("people","A speech system serves people, not averages.","quote","A mean score can hide an accent, language, health condition, or room where the system fails. The atlas keeps evaluation groups and deployment conditions visible.",dict(eyebrow="Theme 6",h1=("Who is heard", "and who is missed?"),text=("Name the group.","Name the failure."),who="An evaluation rule for the reader")),
      ("evidence","Read a paper by its claim and its stop sign.","number","The paper cards use two fixed labels. “What they did” records the method or test. “Where it stops” records the stated limit or the boundary of the review.",dict(eyebrow="Evidence",h1=("What they did", "and where it stops"),value="2",label="Lines kept apart",text="The first is a source record. The second is a boundary. Neither is silently turned into a broader claim.",cards=[{"label":"Method","value":"recorded","note":"paper wording"},{"label":"Limit","value":"visible","note":"scope and failure","key":True},{"label":"Advice","value":"trace","note":"open the source"}])),
      ("start","Start with the question.","quote","Choose the theme closest to your work. Read the ordinary problem. Inspect the mechanism drawing. Then open the paper record and check what it measured and what it did not.",dict(eyebrow="How to use the atlas",h1=("Question first.", "Evidence second."),text=("Hear the signal.","Check the consequence."),who="Speech research atlas")),
    ]
    return specs

def build_deck():
    from PIL import Image
    from playwright.sync_api import sync_playwright
    P.mkdir(exist_ok=True); src=P/"_src"; out=P/"slides"; src.mkdir(exist_ok=True)
    if out.exists(): shutil.rmtree(out)
    out.mkdir(); S=slides(); files=[]; css="html,body{margin:0;width:1920px;height:1080px;overflow:hidden}.ck-stage{width:1920px!important;height:1080px!important;aspect-ratio:auto!important}.ck-stage>.slide{transform:none!important}"
    for i,(key,alt,kind,notes,k) in enumerate(S,1):
        body=C.slide(kind,brand=BRAND,n=i,total=len(S),foot="Speech research atlas",src="Speech papers and source boundaries are on the atlas.",**k); f=f"{i:02d}-{key}"; files.append(f)
        (src/f"{f}.html").write_text(f'<!doctype html><link rel="stylesheet" href="../../kit/tokens.css"><link rel="stylesheet" href="../../kit/boards.css"><link rel="stylesheet" href="../../kit/course.css"><link rel="stylesheet" href="../../kit/slides.css"><style>{css}</style>{body}')
    with sync_playwright() as pw:
        b=pw.chromium.launch(); pg=b.new_page(viewport={"width":1920,"height":1080})
        for f in files: pg.goto((src/f"{f}.html").as_uri()); pg.wait_for_timeout(100); pg.screenshot(path=str(out/f"{f}.png")); Image.open(out/f"{f}.png").convert("RGB").save(out/f"{f}.jpg",quality=86); (out/f"{f}.png").unlink()
        b.close()
    imgs=[Image.open(out/f"{f}.jpg").convert("RGB") for f in files]; imgs[0].save(P/f"{DECK}.pdf",save_all=True,append_images=imgs[1:],resolution=144)
    from pptx import Presentation
    from pptx.util import Emu
    prs=Presentation(); prs.slide_width=Emu(12192000); prs.slide_height=Emu(6858000)
    meta=[]
    for f,s in zip(files,S):
        sl=prs.slides.add_slide(prs.slide_layouts[6]); sl.shapes.add_picture(str(out/f"{f}.jpg"),0,0,prs.slide_width,prs.slide_height); sl.notes_slide.notes_text_frame.text=s[3]; meta.append({"file":f,"alt":s[1],"notes":s[3]})
    prs.save(P/f"{DECK}.pptx"); (P/"slides.json").write_text(json.dumps(meta,indent=2)); print("slides",len(meta))
    (P/"index.html").write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Slides · Speech research atlas</title><link rel="stylesheet" href="../tokens.css"><link rel="stylesheet" href="../course.css"><link rel="stylesheet" href="../site.css"><style>main{max-width:900px;margin:50px auto;padding:20px}.nav{margin-bottom:24px;display:flex;gap:12px;flex-wrap:wrap}</style></head><body><main><nav class="nav" aria-label="Back to atlas"><a class="ck-btn" href="../index.html">Atlas home</a><a class="ck-btn" href="../course.html">Plain course</a><a class="ck-btn" href="../video/index.html">Narrated video</a></nav><h1>Speech atlas slides</h1><p>Eight questions, with speaker notes and source boundaries.</p><p class="rs-btns"><a class="ck-btn pri" href="present.html">Open slide viewer</a><a class="ck-btn" href="presenter.html">Presenter notes</a><a class="ck-btn" href="'+DECK+'.pdf">PDF</a><a class="ck-btn" href="'+DECK+'.pptx">PowerPoint</a></p></main></body></html>\n')
    imgs=''.join(f'<img src="slides/{m["file"]}.jpg" alt="{html.escape(m["alt"])}">' for m in meta); js='const a=[...document.querySelectorAll("img")];let i=0;function s(){i=Math.max(0,Math.min(a.length-1,i));a.forEach((x,n)=>x.hidden=n!=i);location.hash=i+1}onkeydown=e=>{if(e.key==="ArrowRight"||e.key===" ")i++;if(e.key==="ArrowLeft")i--;s()};s();'
    (P/"present.html").write_text(f'<meta name="viewport" content="width=device-width"><style>body{{margin:0;background:#1f1915;display:grid;place-items:center;height:100vh}}img{{max-width:100%;max-height:90vh}}</style>{imgs}<script>{js}</script>')
    (P/"presenter.html").write_text(f'<meta charset="utf-8"><title>Presenter</title><body><img id="im"><h2 id="h"></h2><p id="n"></p><script>const x={json.dumps(meta)};let i=0;function s(){{i=Math.max(0,Math.min(x.length-1,i));im.src="slides/"+x[i].file+".jpg";h.textContent=x[i].alt;n.textContent=x[i].notes}}onkeydown=e=>{{i+=e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0;s()}};s()</script>')

def build_video(tts):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    meta=json.loads((P/"slides.json").read_text()); V.mkdir(exist_ok=True); k=Kokoro(f"{tts}/kokoro-v1.0.onnx",f"{tts}/voices-v1.0.bin"); tmp=Path(tempfile.mkdtemp()); clips=[]; cues=[]; now=0.0
    def stamp(t): return f"00:{int(t//60):02d}:{t%60:06.3f}"
    for i,m in enumerate(meta):
        text=m["notes"]; key=hashlib.sha1(text.encode()).hexdigest()[:16]; wav=ROOT/".speech-cache"/f"{key}.wav"; wav.parent.mkdir(exist_ok=True)
        if not wav.exists():
            a,sr=k.create(text,voice="af_bella",speed=.95,lang="en-us"); nz=np.where(abs(a)>.01)[0]; a=a[max(0,nz[0]-int(.03*sr)):nz[-1]+int(.08*sr)]; a=np.concatenate([np.zeros(int(.3*sr)),a,np.zeros(int(.5*sr))]).astype("float32"); sf.write(wav,a,sr)
        info=sf.info(str(wav)); d=info.frames/info.samplerate; cues.append((now+.3,now+d-.5,m["notes"])); now+=d; clip=tmp/f"{i:02d}.mp4"; img=P/"slides"/f"{m['file']}.jpg"; subprocess.run(["ffmpeg","-y","-loglevel","error","-loop","1","-i",str(img),"-i",str(wav),"-vf","scale=1920:1080,format=yuv420p","-c:v","libx264","-preset","veryfast","-tune","stillimage","-c:a","aac","-b:a","96k","-t",f"{d:.3f}",str(clip)],check=True); clips.append(clip)
    lst=tmp/"list.txt"; lst.write_text("".join(f"file '{x}'\n" for x in clips)); mp4=V/f"{VIDEO}.mp4"; subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(lst),"-c","copy","-movflags","+faststart",str(mp4)],check=True); (V/f"{VIDEO}.vtt").write_text("WEBVTT\n\n"+"\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i,(a,b,t) in enumerate(cues,1))); (V/"video.json").write_text(json.dumps({"seconds":round(now,1),"slides":len(meta),"bytes":mp4.stat().st_size})); shutil.rmtree(tmp); print("video",round(now,1),"seconds")
    (V/"index.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Narrated video · Speech research atlas</title><link rel="stylesheet" href="../tokens.css"><link rel="stylesheet" href="../course.css"><link rel="stylesheet" href="../site.css"><style>main{{max-width:1000px;margin:50px auto;padding:20px}}.nav{{margin-bottom:24px;display:flex;gap:12px;flex-wrap:wrap}}</style></head><body><main><nav class="nav" aria-label="Back to atlas"><a class="ck-btn" href="../index.html">Atlas home</a><a class="ck-btn" href="../course.html">Plain course</a><a class="ck-btn" href="../presentation/index.html">Slides</a></nav><h1>Speech atlas narrated video</h1><p>A short walkthrough of the eight themes and source boundaries, with captions.</p><video controls style="max-width:100%;border-radius:8px"><source src="{VIDEO}.mp4" type="video/mp4"><track kind="captions" src="{VIDEO}.vtt" default></video></main></body></html>\n')

if __name__=="__main__":
    build_deck()
    if len(sys.argv)>1 and sys.argv[1]=="video": build_video(sys.argv[2] if len(sys.argv)>2 else "/tmp/recsys-tts")
