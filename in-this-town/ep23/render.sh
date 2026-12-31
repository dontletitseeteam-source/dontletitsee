cd "$(dirname "$0")"
for k in $1; do mkdir -p /root/work/w23/r$k; python3 build.py /root/work/w23/r$k video ${k}of4 > /root/work/w23/r$k.log 2>&1; done
echo RENDERED $1 >> /root/work/w23/render.log
