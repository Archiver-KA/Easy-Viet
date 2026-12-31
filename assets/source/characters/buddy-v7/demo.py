exec(open('test.py').read().split("snap('home')")[0])
import subprocess,base64
ev('''()=>{
 window.requestAnimationFrame=()=>0
 window.film=document.createElement('canvas');film.width=film.height=880
 let c=film.getContext('2d')
 let bg=c.createRadialGradient(440,540,12,440,440,600)
 bg.addColorStop(0,'#517393');bg.addColorStop(1,'#0c1a36')
 window.shot=(i)=>{
  let studioFrame=i<240
  if(studioFrame){
   fitting=true
   let j=Math.floor(i/80),q=i%80
   change(G.sets[j]);spin=360*clamp((q-10)/60)
   spin=360*(spin/360)**2*(3-2*spin/360)
   studio()
   c.fillStyle=bg;c.fillRect(0,0,880,880)
   c.fillStyle='#dcfff4';c.font='bold 23px sans-serif';c.textAlign='center'
   c.fillText(['Dạo phố','Đi học','Mùa lạnh'][j],440,839)
  }else{
   fitting=false
   if(i===240){change(G.sets[1]);select('book')}
   if(i===450)select('cold')
   tick(1/24);paint()
   c.drawImage($('night'),0,0,880,880)
  }
  c.drawImage(screen,0,0,880,880)
  return film.toDataURL('image/jpeg',.94).split(',')[1]
 }
}''')
q=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-r','24','-i','pipe:0','-pix_fmt','yuv420p','-vcodec','libx264','-threads','2','-preset','veryfast','-crf','17','-movflags','+faststart','out/Buddy7.mp4'],stdin=subprocess.PIPE)
for j in range(768):
 q.stdin.write(base64.b64decode(ev('shot('+str(j)+')')))
 if j%120==0:print(j,ev('[mode,clip,f]'),flush=True)
q.stdin.close();assert q.wait()==0
b.close()
