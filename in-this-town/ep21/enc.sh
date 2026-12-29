cd "$(dirname "$0")"
O=../../outputs; R=/root/work/w21
for k in 0 1 2 3; do echo "file '$R/r$k/video_${k}of4.mp4'"; done > $R/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $R/list.txt -c copy $R/all.mp4
ffmpeg -v error -y -i $R/all.mp4 -i $R/r0/mix.wav -map 0:v -map 1:a -vf "hqdn3d=1.2:1.2:2:2" -c:v libx264 -preset medium -crf ${CRF:-23} -maxrate ${MR:-2.85M} -bufsize 5.7M -pix_fmt yuv420p -profile:v high -c:a aac -b:a 192k -movflags +faststart -shortest $O/in-this-town-p21.mp4
echo ENC_DONE $?
