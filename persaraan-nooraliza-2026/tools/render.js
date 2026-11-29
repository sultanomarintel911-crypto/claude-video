// Render index.html ke video (PNG → ffmpeg). Guna: node tools/render.js out/video.mp4 [fps] | node tools/render.js --stills out/ t1 t2 ...
const { chromium } = require('playwright'); const path = require('path'); const { spawn } = require('child_process');
const D = path.dirname(__dirname);
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(D, process.env.PAGE || 'index.html') + '?render'); await p.evaluate(() => window.READY);
  const shot = async t => { if (process.env.BGVID) await p.evaluate(async t => { const [a, b, w] = window.BG_FRAMES(t); await window.setBG(a, b, w); }, t); await p.evaluate(t => window.render(t), t); return p.locator('canvas').screenshot({ type: 'jpeg', quality: 95 }); };
  const a = process.argv.slice(2);
  if (a[0] === '--stills') { for (const t of a.slice(2)) { require('fs').writeFileSync(path.join(a[1], `still_${t}.png`), await shot(+t)); } }
  else {
    const fps = +(a[1] || 30), N = 30 * fps;
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', a[0]], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < N; i++) { const buf = await shot(i / fps); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 === 0) process.stdout.write(`${i}/${N}\n`); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close();
})();
