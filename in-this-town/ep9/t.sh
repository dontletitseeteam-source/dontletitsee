IMGDIR=${IMGDIR:-$PWD/img} MASKDIR=${MASKDIR:-$PWD/masks} python3 build.py /root/work/w9/b $1 $2 2>&1 | grep -v "^{" | tail -8
