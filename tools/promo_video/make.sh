#!/bin/bash
# Promo video: ./make.sh <lang> <work_dir> <out.mp4>     (20 s, 1080 x 1920, about 12 minutes; SKIP_FRAMES=1 redoes only the sound)
# Frames: video.html in headless Chrome. Music: the soft style of skill-kit-atelier.
# Voice: fr and en with Piper on this computer (nothing goes online); ar with Microsoft Hamed (voice_edge.py: the 5 lines are sent online).
set -eo pipefail
G=$1; mkdir -p "$2/vo" "$(dirname "$3")"; V=$(realpath "$2"); OUT=$(realpath -m "$3")   # paths first: they are relative to where you call it
cd "$(dirname "$0")"
S=~/.claude/skills/skill-kit-atelier/scripts; SNAP=/snap/core22/current/usr; M=~/Desktop/00_khedma/teasers/tools/voix-piper
case $G in fr) VOICE=fr_FR-tom-medium; SPEED=1.0;; en) VOICE=en_US-ryan-medium; SPEED=1.0;; ar) ;; esac
CUTS="0 4.2 8.2 12.2 16.2"; LEAD=0.3; [ $G != ar ] || { CUTS="0 2.7 5.7 8.7 12.2"; LEAD=0.1; }   # the cuts fall on beats of the music
# The Piper venv was built for Python 3.10: it runs with the one inside the core22 snap.
py310(){ PYTHONHOME=$SNAP PYTHONPATH=~/.local/share/skill-kit-atelier/venv/lib/python3.10/site-packages $SNAP/bin/python3.10 -s "$@"; }
[ -f "$V/music.wav" ] || python3 $S/music.py doux "$V/music.wav"
[ $G != ar ] || py310 voice_edge.py voice_ar.txt "$V/vo" +15% $LEAD $CUTS
k=0
while IFS= read -r line; do
  k=$((k+1)); r="$V/vo/raw_${G}_$k"
  if [ $G = ar ]; then ffmpeg -nostdin -y -loglevel error -i "$r.mp3" "$r.wav"
  else printf '%s' "$line" | py310 -m piper_tts -m $M/$VOICE.onnx -f "$r.wav" --length-scale $SPEED --sentence-silence 0.18 2>/dev/null; fi
  ffmpeg -nostdin -y -loglevel error -i "$r.wav" -ac 1 -ar 48000 "$V/vo/${G}_neo_$k.wav"
  echo "voice $k: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V/vo/${G}_neo_$k.wav") s"
done < "voice_$G.txt"
lufs(){ ffmpeg -nostdin -hide_banner -i "$1" -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}'; }
sed "s/^CUTS = .*/CUTS = [${CUTS// /, }]/; s/^LEAD = .*/LEAD = $LEAD/" $S/mixvo.py > "$V/mixvo.py"
python3 "$V/mixvo.py" "$V/music.wav" $G neo "$V/mix0_$G.wav" 0 "$V/vo" >/dev/null
python3 "$V/mixvo.py" "$V/music.wav" $G neo "$V/mix_$G.wav" "$(python3 -c "print(round(-14-($(lufs "$V/mix0_$G.wav")),2))")" "$V/vo" >/dev/null
[ -n "$SKIP_FRAMES" ] || { rm -rf "$V/frames_$G"; sed "s/|| 'fr', X = TEXTS/|| '$G', X = TEXTS/" video.html > "video_$G.tmp.html"; node $S/capture.mjs "video_$G.tmp.html" "$V/frames_$G" 30 20; rm "video_$G.tmp.html"; }
ffmpeg -nostdin -y -loglevel error -framerate 30 -i "$V/frames_$G/f_%04d.png" -i "$V/mix_$G.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$V/out_$G.mp4"
mv "$V/out_$G.mp4" "$OUT"
echo "$OUT: $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"), $(lufs "$OUT") LUFS"
