VODIR=$PWD/audio python3 build.py /root/work/w8 $1 $2 2>&1 | grep -v "^{" | tail -4
