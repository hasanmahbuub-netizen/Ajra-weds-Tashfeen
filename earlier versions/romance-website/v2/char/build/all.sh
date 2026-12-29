cd /tmp/c;(python3 build.py A ${1:-1024} >A.log 2>&1 & python3 build.py T ${1:-1024} >T.log 2>&1 ;wait); grep -hE 'Error|built|max' A.log T.log
python3 merge.py /tmp/c/couple_faces.blend 2>&1 | grep -E 'OK|Err|PEN'|cut -c1-110
