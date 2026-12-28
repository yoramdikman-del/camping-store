i=$1; o=$i${SITE:+_tt}; python3 pop.py $i go 2>/dev/null; python3 -W ignore audio_pop.py $i >/dev/null || echo AUDIOFAIL
ffmpeg -v error -y -i ${o}_v.mp4 -i ${o}_mix.wav -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $2.mp4 2>/dev/null
echo $i $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $2.mp4) $(ffmpeg -i $2.mp4 -af volumedetect -f null - 2>&1 | grep -oE "(mean|max)_volume: [-0-9.]+ dB")
