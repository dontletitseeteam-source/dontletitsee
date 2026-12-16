VODIR=$PWD/audio python3 build.py /root/work/w7 $1 $2 2>&1 | grep -v "^{" | tail -4
