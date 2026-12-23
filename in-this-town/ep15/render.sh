cd /home/claude/dontletitsee/in-this-town/ep15
for k in $1; do mkdir -p /root/work/w15/r$k; python3 build.py /root/work/w15/r$k video ${k}of4 > /root/work/w15/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w15/render.log
