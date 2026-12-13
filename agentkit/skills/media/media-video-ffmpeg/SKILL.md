---
name: media-video-ffmpeg
description: Process video and audio with ffmpeg - trim, concat, resize/crop for vertical, subtitles, audio normalize, compress, thumbnails. 영상 편집, 자막 입히기, 영상 변환, 압축.
---
# ffmpeg recipes

Use `-preset veryfast` for drafts; slower presets only for the final export. Keep originals; output to `out/`.
- Trim (no re-encode): `ffmpeg -ss 00:00:05 -to 00:00:20 -i in.mp4 -c copy out/clip.mp4`
- Vertical 9:16: `ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy out/v.mp4`
- Burn subtitles: `ffmpeg -i in.mp4 -vf subtitles=subs.srt -preset veryfast out/sub.mp4`
- Normalize audio: `ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy out/norm.mp4`
- Compress: `ffmpeg -i in.mp4 -c:v libx264 -crf 23 -preset veryfast -c:a aac -b:a 128k out/small.mp4`
- Thumbnail: `ffmpeg -ss 00:00:03 -i in.mp4 -frames:v 1 out/thumb.jpg`
- Concat: list files in `list.txt` as `file 'a.mp4'`, then `ffmpeg -f concat -safe 0 -i list.txt -c copy out/all.mp4`
Check duration and streams with `ffprobe` after each step.
