# args: <frames folder from anim_video.py> <out.mp4 (absolute)>. Labels each segment and joins them (ffmpeg).
cd "$1" || exit 1; rm -f seg_*.mp4 list.txt; F="fontfile='C\:/Windows/Fonts/arialbd.ttf'"
mk(){ # number, frames, title, extra filter, label of the old side
 ffmpeg -y -loglevel error -framerate 30 -i $2_%04d.jpg -vf "$4 drawtext=$F:text='$3':x=(w-tw)/2:y=20:fontsize=40:fontcolor=white,drawtext=$F:text='${5:-${OLD:-OLD}}':x=w*0.25-tw/2:y=76:fontsize=34:fontcolor=0xffb46a,drawtext=$F:text='NEW':x=w*0.75-tw/2:y=76:fontsize=34:fontcolor=0x8df08d,format=yuv420p" -c:v libx264 -preset slow -crf 19 seg_$1.mp4; echo "file seg_$1.mp4" >> list.txt; }
# env OLD: label of the left side when the older set has its own crouch and roll clips
[ -z "$OLD" ] && { G="OLD (crouch faked in code)"; H="OLD (no roll clip)"; }
mk 1 idle "Standing"; mk 2 walk "Walk"; mk 3 walk "Walk backwards" "reverse,trim=end_frame=45,setpts=PTS-STARTPTS,"; mk 4 run "Run  5 m/s"; mk 5 fire "Fire"
mk 6 cidle "Crouch" "" "$G"; mk 7 cwalk "Crouch walk  2.4 m/s" "" "$G"; mk 8 roll "Roll  game speed" "" "$H"; mk 9 rollslow "Roll  1/4 speed" "" "$H"
ffmpeg -y -loglevel error -f concat -i list.txt -c copy "$2"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$2"
