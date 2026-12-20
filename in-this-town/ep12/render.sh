# render parts k of 4 into separate work dirs (parallel runs in one dir overwrite each other's audio): bash render.sh "0 2"
cd /home/claude/dontletitsee/in-this-town/ep12
for k in $1; do mkdir -p /root/work/w12/r$k; python3 build.py /root/work/w12/r$k video ${k}of4 > /root/work/w12/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w12/render.log
