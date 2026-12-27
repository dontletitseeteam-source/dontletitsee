cd /home/user/dontletitsee/in-this-town/ep19
for k in $1; do mkdir -p /root/work/w19/r$k; python3 build.py /root/work/w19/r$k video ${k}of4 > /root/work/w19/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w19/render.log
