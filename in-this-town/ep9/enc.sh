O=/home/claude/dontletitsee/outputs
ffmpeg -v error -y -i /root/work/w9/all.mp4 -i /root/work/w9/r0/mix.wav -map 0:v -map 1:a -vf "hqdn3d=1.2:1.2:2:2" -c:v libx264 -preset medium -crf 22 -maxrate 3.1M -bufsize 6.0M -pix_fmt yuv420p -profile:v high -c:a aac -b:a 192k -movflags +faststart -shortest $O/in-this-town-p9.mp4
echo ENC_DONE $? >> /root/work/w9/render.log
