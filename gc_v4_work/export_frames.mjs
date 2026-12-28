// Deterministic frame export: npm install && npm run export -- --url http://127.0.0.1:8000 --out canyon-loop.mp4
// Requires Chromium (Playwright) and ffmpeg in PATH.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import process from 'node:process';

const args=process.argv.slice(2);
const arg=(name,def)=>{const i=args.indexOf(name);return i>=0?args[i+1]:def;};
const url=arg('--url','http://127.0.0.1:8000');
const out=arg('--out','grand-city-loop.mp4');
const frames=Number(arg('--frames','900'));
const fps=Number(arg('--fps','30'));
const browser=await chromium.launch({headless:true,args:['--use-gl=angle','--use-angle=swiftshader','--enable-webgl']});
const page=await browser.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});
await page.addInitScript(()=>{let clock=0,queue=[];window.requestAnimationFrame=cb=>(queue.push(cb),queue.length);window.cancelAnimationFrame=()=>{};window.__stepFrame=async ms=>{clock+=ms;const batch=queue.splice(0);for(const cb of batch)cb(clock);await new Promise(r=>setTimeout(r,0));};});
await page.goto(url,{waitUntil:'networkidle'});
await page.locator('#start').click();
const ff=spawn('ffmpeg',['-y','-f','image2pipe','-vcodec','png','-framerate',String(fps*8),'-i','-','-vf',`tmix=frames=8:weights='1 1 1 1 1 1 1 1',fps=${fps}`,'-an','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
for(let f=0;f<frames*8;f++){await page.evaluate(ms=>window.__stepFrame(ms),1000/(fps*8));const png=await page.screenshot({type:'png'});if(!ff.stdin.write(png))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise((resolve,reject)=>ff.on('close',code=>code===0?resolve():reject(new Error(`ffmpeg exited ${code}`))));
await browser.close();console.log(`Wrote ${out}`);
