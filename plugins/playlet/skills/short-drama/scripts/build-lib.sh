#!/bin/bash
# Edit helpers for one episode, run in the Buzzy sandbox inside the episode folder.
# Source this file from the episode's edit list (see references/ep6-edit.sh):
#   source build-lib.sh
#   seg  <clip> <in> <out> [extra video filter]      a piece of a clip with its own sound
#   jseg <vclip> <vin> <vout> <aclip> <ain> <aout>   picture from one clip, sound from another (J-cut)
#   black <dur> [drawtext filter]                    black card (title, end card, beat)
#   lab <textfile>                                   drawtext for a place/time label (first 3 s)
#   title_card <series.txt> <episode.txt>            filter for the title card
#   end_card <series.txt> <next.txt>                 filter for the end card
#   bubble <sender.txt> <line1.txt> <line2.txt> <from> <to>   phone-message box
#   finish                                           concatenates everything into cut.mov
# Each segment is normalised to 720x1280, 30 fps, 48 kHz stereo PCM so concat can copy.
set -e
F=${FONT:-/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc}
V="scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=30,format=yuv420p"
A="aresample=48000,aformat=channel_layouts=stereo"
mkdir -p seg; rm -f seg/*.mp4 list.txt
_i=0
_next(){ _i=$((_i+1)); _o=seg/$(printf %02d $_i).mp4; }
_done(){ mv "$_o.mov" "$_o"; echo "file '$_o'" >> list.txt; }

seg(){
  _next
  ffmpeg -y -loglevel error -ss "$2" -to "$3" -i "$1.mp4" -vf "$V${4:+,$4}" -af "$A" \
    -c:v libx264 -crf 18 -c:a pcm_s16le -f mov "$_o.mov"; _done
}
jseg(){
  _next
  ffmpeg -y -loglevel error -ss "$2" -to "$3" -i "$1.mp4" -ss "$5" -to "$6" -i "$4.mp4" \
    -map 0:v -map 1:a -vf "$V" -af "$A" -shortest -c:v libx264 -crf 18 -c:a pcm_s16le -f mov "$_o.mov"; _done
}
# picture from a clip over a prepared wav (e.g. a line with a stumble cut out)
wseg(){ # <vclip> <vin> <wav>
  _next
  local d; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$3")
  ffmpeg -y -loglevel error -ss "$2" -t "$d" -i "$1.mp4" -i "$3" -map 0:v -map 1:a -vf "$V" -af "$A" \
    -c:v libx264 -crf 18 -c:a pcm_s16le -f mov "$_o.mov"; _done
}
black(){
  _next
  ffmpeg -y -loglevel error -f lavfi -i "color=black:s=720x1280:r=30:d=$1" -f lavfi -i anullsrc=r=48000:cl=stereo \
    -t "$1" -vf "format=yuv420p${2:+,$2}" -c:v libx264 -crf 18 -c:a pcm_s16le -f mov "$_o.mov"; _done
}
lab(){
  echo "drawtext=fontfile=$F:textfile=$1:fontsize=34:fontcolor=white:shadowcolor=black@0.7:shadowx=2:shadowy=2:x=(w-tw)/2:y=140:alpha='if(lt(t,0.3),t/0.3,if(lt(t,2.6),1,if(lt(t,3.0),(3.0-t)/0.4,0)))'"
}
title_card(){
  echo "drawtext=fontfile=$F:textfile=$1:fontsize=76:fontcolor=0xE03030:x=(w-tw)/2:y=(h/2)-80:alpha='min(1,t/0.4)',drawtext=fontfile=$F:textfile=$2:fontsize=30:fontcolor=0xBBBBBB:x=(w-tw)/2:y=(h/2)+20:alpha='min(1,max(0,(t-0.4)/0.4))'"
}
end_card(){
  echo "drawtext=fontfile=$F:textfile=$1:fontsize=60:fontcolor=0xE03030:x=(w-tw)/2:y=(h/2)-60:alpha='min(1,t/0.5)',drawtext=fontfile=$F:textfile=$2:fontsize=30:fontcolor=0xBBBBBB:x=(w-tw)/2:y=(h/2)+20:alpha='min(1,max(0,(t-0.6)/0.5))'"
}
bubble(){
  local en="enable='between(t,$4,$5)'"
  echo "drawbox=x=60:y=110:w=600:h=150:color=0x202428@0.88:t=fill:$en,drawtext=fontfile=$F:textfile=$1:fontsize=26:fontcolor=0x9AA4AE:x=90:y=128:$en,drawtext=fontfile=$F:textfile=$2:fontsize=32:fontcolor=white:x=90:y=166:$en,drawtext=fontfile=$F:textfile=$3:fontsize=32:fontcolor=white:x=90:y=208:$en"
}
finish(){
  ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy -f mov cut.mov
  echo "cut.mov $(ffprobe -v error -show_entries format=duration -of csv=p=0 cut.mov)s, $_i segments"
}
