"""Headless SDL checks, not interactive/display FPS evidence."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT']='1'
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('aim_app',ROOT/'main.py');app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)
pg=app.pygame;checks=[]
def check(name,passed,**detail):checks.append(dict(name=name,passed=bool(passed),**detail))
t=app.Target(100,100);t.size=10
for name,x,y,expected in [('center',100,100,True),('boundary',110,100,True),('outside',110.01,100,False)]:check('collision '+name,t.collide(x,y)==expected)
lifetimes={}
for radius in (10,30,80):
    t=app.Target(100,100);maximum=0;count=0
    while count<2000:
        t.update(radius);count+=1;maximum=max(maximum,t.size)
        if t.size<=0:break
    check('grow/shrink expiry radius '+str(radius),count<2000 and maximum<=radius and not t.grow,updates=count,maxRadius=maximum)
    lifetimes[str(radius)]={'updatesToExpiry':count,'simulatedSecondsAt30UpdatesPerSecond':count/30,'simulatedSecondsAt60UpdatesPerSecond':count/60,'limitation':'Derived from update count, not achieved/display FPS.'}
clock=SimpleNamespace(value=0.0);app.time=SimpleNamespace(time=lambda:clock.value)
marker=app.HitMarker(1,1);clock.value=.199;check('marker before expiry',not marker.is_expired());clock.value=.201;check('marker after expiry',marker.is_expired())
state=app.reset_game();initial=state['start_time'];clock.value=2;app.pause_game(state);clock.value=7;app.resume_game(state,app.get_default_settings())
check('pause duration excluded',state['start_time']==initial+5 and state['pause_start']is None)
reset=app.reset_game();check('reset clears gameplay counters/zones',not reset['targets']and not reset['hit_markers']and reset['clicks']==reset['target_hits']==reset['misses']==0 and not reset['game_over'])
settings=app.get_default_settings()
for key,_,minimum,maximum,step,_,rect in app.get_slider_controls():
    check(key+' slider minimum',app.get_slider_value(rect.left-100,rect,minimum,maximum,step)==minimum)
    check(key+' slider maximum',app.get_slider_value(rect.right+100,rect,minimum,maximum,step)==maximum)
    event=pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(rect.right,rect.centery));app.handle_settings_event(event,settings)
    check(key+' setting applies maximum',settings[key]==maximum)
saved=(app.MUSIC_PATH,app.HIT_SOUND_DIR,app.HIT_MARKER_PATH)
app.MUSIC_PATH=app.HIT_SOUND_DIR=app.HIT_MARKER_PATH=str(ROOT/'nonexistent-evidence-assets')
assets=app.load_game_assets();check('missing optional assets handled',assets=={'hit_marker':None,'hit_sounds':[],'music_loaded':False})
app.MUSIC_PATH,app.HIT_SOUND_DIR,app.HIT_MARKER_PATH=saved
for radius in (10,80):
    padding=max(app.TARGET_PADDING,radius)
    check('configured spawn area inside window radius '+str(radius),padding-radius>=0 and app.WIDTH-padding+radius<=app.WIDTH and app.INFO_BAR_HEIGHT+padding-radius>=app.INFO_BAR_HEIGHT and app.HEIGHT-padding+radius<=app.HEIGHT)
timings={}
for n in (1,10):
    samples=[]
    for i in range(110):
        targets=[app.Target(100+j*20,200)for j in range(n)]
        for target in targets:target.size=15
        start=time.perf_counter_ns()
        for target in targets:target.update(30)
        app.draw(app.WIN,targets,[],app.get_default_settings(),{'hit_marker':None})
        pg.display.update();elapsed=(time.perf_counter_ns()-start)/1e6
        if i>=10:samples.append(elapsed)
    timings[str(n)]={'targets':n,'samples':100,'warmups':10,'medianHeadlessUpdateDrawMs':statistics.median(samples),'p95Ms':sorted(samples)[94],'p99Ms':sorted(samples)[98],'rawMs':samples,'limitation':'SDL dummy software update/draw only, no FPS cap, browser, compositor or physical latency.'}
# Execute the actual loop with scripted events, retaining frame states.
frames=[];schedule=iter([[pg.event.Event(app.TARGET_EVENT),pg.event.Event(app.TARGET_EVENT)],[pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(400,400))],[pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=app.SETTINGS_BUTTON.center)],[pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(550,420))],[pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=app.SETTINGS_BUTTON.center)],[pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE)],[pg.event.Event(pg.QUIT)]])
old_get=pg.event.get;old_pos=pg.mouse.get_pos;old_update=pg.display.update;old_rand=app.random.randint;old_assets=app.load_game_assets
def frame_capture():
    local=sys._getframe(1).f_locals;state=local.get('game_state',{})
    frames.append({k:state.get(k)for k in ('clicks','target_hits','misses','game_over') }|{'targets':len(state.get('targets',[])),'settingsOpen':local.get('settings_open'),'targetSize':local.get('settings',{}).get('target_size')})
    old_update()
pg.event.get=lambda:next(schedule,[pg.event.Event(pg.QUIT)]);pg.mouse.get_pos=lambda:(400,400);pg.display.update=frame_capture;app.random.randint=lambda a,b:400;app.load_game_assets=lambda:{'hit_marker':None,'hit_sounds':[],'music_loaded':False}
try:app.main()
finally:pg.event.get=old_get;pg.mouse.get_pos=old_pos;pg.display.update=old_update;app.random.randint=old_rand;app.load_game_assets=old_assets
check('scripted settings open resets gameplay',frames[2]['settingsOpen']and frames[2]['clicks']==0 and frames[2]['targets']==0)
check('scripted setting updates radius',frames[3]['targetSize']==80 and frames[3]['settingsOpen'])
check('scripted settings close resumes',not frames[4]['settingsOpen'])
check('scripted escape reset',frames[5]['clicks']==frames[5]['target_hits']==frames[5]['misses']==0)
check('scripted quit exits loop',len(frames)==7)
report={'schemaVersion':1,'utc':time.time(),'baseRevision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()),'python':platform.python_version(),'os':platform.platform(),'pygame':pg.version.ver,'sourceSha256':hashlib.sha256((ROOT/'main.py').read_bytes()).hexdigest(),'layer':'actual imported Pygame app, SDL dummy video/audio; scripted loop events; no visible window','checks':checks,'summary':{'checks':len(checks),'passed':sum(c['passed']for c in checks),'failed':sum(not c['passed']for c in checks)},'lifetimes':lifetimes,'headlessTimings':timings,'scriptedFrames':frames,'overlapObservation':frames[1],'limitations':['One click can hit both overlapping targets in this controlled loop; not an accuracy statistic.','Spawn bounds checked arithmetically from configured formula; random distribution not evaluated.','No achieved physical-display FPS, sustained memory, corrupt-assets/audio-device or human interaction result.','No production behavior changes; absent assets supplied only for isolated tests.']}
out=ROOT/'docs/evidence/baseline-01.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2),encoding='utf-8');print(report['summary'])
raise SystemExit(int(any(not c['passed']for c in checks)))
