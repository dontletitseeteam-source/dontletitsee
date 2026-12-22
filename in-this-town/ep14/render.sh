cd /home/claude/dontletitsee/in-this-town/ep14
for k in $1; do mkdir -p /root/work/w14/r$k; python3 build.py /root/work/w14/r$k video ${k}of4 > /root/work/w14/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w14/render.log
