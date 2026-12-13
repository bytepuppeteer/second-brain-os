---
name: media-image-edit
description: Edit or batch-process images - instruction prompts for AI editing, plus ImageMagick/Pillow scripts for resize, crop, convert, watermark. 이미지 편집, 이미지 일괄 변환, 리사이즈.
---
# Image edit

AI edit prompt: state what changes AND what must stay identical (face, logo, layout, colors).

Batch by code (keep originals; write to `out/`):
- Resize: `magick mogrify -path out -resize 1600x1600\> -quality 85 *.jpg`
- Convert: `magick mogrify -path out -format webp *.png`
- Crop to 1:1: `magick in.jpg -gravity center -crop 1:1 +repage out/in.jpg`
Check one output visually before running the whole batch.
