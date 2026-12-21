cd /home/claude/dontletitsee/in-this-town/ep13
for k in $1; do mkdir -p /root/work/w13/r$k; python3 build.py /root/work/w13/r$k video ${k}of4 > /root/work/w13/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w13/render.log
