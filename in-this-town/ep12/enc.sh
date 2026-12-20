# join the 4 parts, put the mix under them, encode under 19 MB
W=/root/work/w12; O=/home/claude/dontletitsee/outputs
printf "file '%s'\n" $W/r0/video_0of4.mp4 $W/r1/video_1of4.mp4 $W/r2/video_2of4.mp4 $W/r3/video_3of4.mp4 > $W/parts.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/parts.txt -c copy $W/all.mp4
ffmpeg -v error -y -i $W/all.mp4 -i $W/r0/mix.wav -map 0:v -map 1:a -vf "hqdn3d=1.2:1.2:2:2" -c:v libx264 -preset medium -crf ${CRF:-22} -maxrate ${MAXR:-3.1M} -bufsize 6.0M -pix_fmt yuv420p -profile:v high -c:a aac -b:a 192k -movflags +faststart -shortest $O/in-this-town-p12.mp4
echo ENC_DONE $? >> $W/render.log
