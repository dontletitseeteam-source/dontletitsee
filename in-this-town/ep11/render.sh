# render parts k of 4 into separate work dirs (parallel runs in one dir overwrite each other's audio): bash render.sh "0 2"
cd /home/claude/dontletitsee/in-this-town/ep11
for k in $1; do mkdir -p /root/work/w11/r$k; VODIR=$PWD/audio python3 build.py /root/work/w11/r$k video ${k}of4 > /root/work/w11/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w11/render.log
