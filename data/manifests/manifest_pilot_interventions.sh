#!/usr/bin/env bash
set -euo pipefail

mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0001.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0001__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0001__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0001.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0001__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0001.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0001__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0001.mp4 -i data/clips/A1_pen_occluded/A1_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0001__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0001__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0001__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0002.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0002__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0002__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0002.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0002__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0002.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0002__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0002.mp4 -i data/clips/A1_pen_occluded/A1_0019.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0002__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0002__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0002__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0003.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0003__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0003__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0003.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0003__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0003.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0003__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0003.mp4 -i data/clips/A1_pen_occluded/A1_0018.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0003__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0003__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0003__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0004.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0004__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0004__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0004.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0004__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0004.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0004__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0004.mp4 -i data/clips/A1_pen_occluded/A1_0021.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0004__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0004__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0004__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0005.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0005__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0005__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0005.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0005__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0005.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0005__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0005.mp4 -i data/clips/A1_pen_occluded/A1_0017.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0005__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0005__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0005__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0006.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0006__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0006__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0006.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0006__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0006.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0006__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0006.mp4 -i data/clips/A1_pen_occluded/A1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0006__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0006__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0006__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0007.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0007__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0007__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0007.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0007__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0007.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0007__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0007.mp4 -i data/clips/A1_pen_occluded/A1_0019.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0007__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0007__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0007__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0008.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0008__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0008__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0008.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0008__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0008.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0008__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0008.mp4 -i data/clips/A1_pen_occluded/A1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0008__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0008__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0008__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0009.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0009__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0009__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0009.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0009__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0009.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0009__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0009.mp4 -i data/clips/A1_pen_occluded/A1_0021.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0009__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0009__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0009__fps_5.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0010.mp4 -c:v copy -an data/interventions/A1_pen_occluded/A1_0010__video_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A1_pen_occluded/A1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A1_pen_occluded/A1_0010__audio_only.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0010.mp4 -itsoffset 0.3 -i data/clips/A1_pen_occluded/A1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0010__desync_300ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0010.mp4 -itsoffset 1.0 -i data/clips/A1_pen_occluded/A1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0010__desync_1000ms.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0010.mp4 -i data/clips/A1_pen_occluded/A1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A1_pen_occluded/A1_0010__audio_swap.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0010__fps_2.mp4
mkdir -p data/interventions/A1_pen_occluded
ffmpeg -y -hide_banner -loglevel error -i data/clips/A1_pen_occluded/A1_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A1_pen_occluded/A1_0010__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0001.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0001__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0001__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0001.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0001__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0001.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0001__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0001.mp4 -i data/clips/A2_lip_silent/A2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0001__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0001__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0001__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0002.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0002__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0002__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0002.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0002__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0002.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0002__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0002.mp4 -i data/clips/A2_lip_silent/A2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0002__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0002__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0002__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0003.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0003__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0003__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0003.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0003__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0003.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0003__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0003.mp4 -i data/clips/A2_lip_silent/A2_0012.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0003__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0003__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0003__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0004.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0004__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0004__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0004.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0004__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0004.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0004__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0004.mp4 -i data/clips/A2_lip_silent/A2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0004__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0004__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0004__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0005.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0005__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0005__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0005.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0005__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0005.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0005__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0005.mp4 -i data/clips/A2_lip_silent/A2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0005__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0005__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0005__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0006.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0006__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0006__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0006.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0006__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0006.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0006__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0006.mp4 -i data/clips/A2_lip_silent/A2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0006__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0006__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0006__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0007.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0007__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0007__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0007.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0007__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0007.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0007__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0007.mp4 -i data/clips/A2_lip_silent/A2_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0007__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0007__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0007__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0008.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0008__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0008__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0008.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0008__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0008.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0008__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0008.mp4 -i data/clips/A2_lip_silent/A2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0008__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0008__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0008__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0009.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0009__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0009__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0009.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0009__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0009.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0009__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0009.mp4 -i data/clips/A2_lip_silent/A2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0009__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0009__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0009__fps_5.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0010.mp4 -c:v copy -an data/interventions/A2_lip_silent/A2_0010__video_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/A2_lip_silent/A2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/A2_lip_silent/A2_0010__audio_only.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0010.mp4 -itsoffset 0.3 -i data/clips/A2_lip_silent/A2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0010__desync_300ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0010.mp4 -itsoffset 1.0 -i data/clips/A2_lip_silent/A2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0010__desync_1000ms.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0010.mp4 -i data/clips/A2_lip_silent/A2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/A2_lip_silent/A2_0010__audio_swap.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0010__fps_2.mp4
mkdir -p data/interventions/A2_lip_silent
ffmpeg -y -hide_banner -loglevel error -i data/clips/A2_lip_silent/A2_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/A2_lip_silent/A2_0010__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0001.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0001__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0001__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0001.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0001__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0001.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0001__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0001.mp4 -i data/clips/B1_card_cup_perm/B1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0001__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0001__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0001__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0002.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0002__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0002__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0002.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0002__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0002.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0002__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0002.mp4 -i data/clips/B1_card_cup_perm/B1_0016.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0002__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0002__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0002__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0003.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0003__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0003__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0003.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0003__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0003.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0003__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0003.mp4 -i data/clips/B1_card_cup_perm/B1_0018.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0003__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0003__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0003__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0004.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0004__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0004__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0004.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0004__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0004.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0004__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0004.mp4 -i data/clips/B1_card_cup_perm/B1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0004__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0004__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0004__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0005.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0005__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0005__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0005.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0005__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0005.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0005__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0005.mp4 -i data/clips/B1_card_cup_perm/B1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0005__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0005__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0005__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0006.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0006__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0006__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0006.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0006__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0006.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0006__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0006.mp4 -i data/clips/B1_card_cup_perm/B1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0006__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0006__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0006__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0007.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0007__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0007__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0007.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0007__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0007.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0007__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0007.mp4 -i data/clips/B1_card_cup_perm/B1_0011.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0007__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0007__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0007__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0008.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0008__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0008__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0008.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0008__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0008.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0008__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0008.mp4 -i data/clips/B1_card_cup_perm/B1_0014.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0008__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0008__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0008__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0009.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0009__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0009__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0009.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0009__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0009.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0009__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0009.mp4 -i data/clips/B1_card_cup_perm/B1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0009__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0009__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0009__fps_5.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0010.mp4 -c:v copy -an data/interventions/B1_card_cup_perm/B1_0010__video_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B1_card_cup_perm/B1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B1_card_cup_perm/B1_0010__audio_only.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0010.mp4 -itsoffset 0.3 -i data/clips/B1_card_cup_perm/B1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0010__desync_300ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0010.mp4 -itsoffset 1.0 -i data/clips/B1_card_cup_perm/B1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0010__desync_1000ms.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0010.mp4 -i data/clips/B1_card_cup_perm/B1_0017.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B1_card_cup_perm/B1_0010__audio_swap.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0010__fps_2.mp4
mkdir -p data/interventions/B1_card_cup_perm
ffmpeg -y -hide_banner -loglevel error -i data/clips/B1_card_cup_perm/B1_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B1_card_cup_perm/B1_0010__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0001__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0001__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0001__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0001__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0001__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0001__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0001__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0002__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0002__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0002__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0002__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -i data/clips/B2_sleight_of_hand/B2_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0002__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0002__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0002__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0003__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0003__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0003__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0003__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -i data/clips/B2_sleight_of_hand/B2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0003__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0003__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0003__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0004__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0004__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0004__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0004__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -i data/clips/B2_sleight_of_hand/B2_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0004__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0004__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0004__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0005__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0005__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0005__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0005__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0005__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0005__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0005__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0006__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0006__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0006__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0006__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0006__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0006__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0006__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0007__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0007__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0007__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0007__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -i data/clips/B2_sleight_of_hand/B2_0011.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0007__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0007__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0007__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0008__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0008__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0008__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0008__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -i data/clips/B2_sleight_of_hand/B2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0008__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0008__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0008__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0009__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0009__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0009__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0009__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -i data/clips/B2_sleight_of_hand/B2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0009__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0009__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0009__fps_5.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -c:v copy -an data/interventions/B2_sleight_of_hand/B2_0010__video_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/B2_sleight_of_hand/B2_0010__audio_only.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -itsoffset 0.3 -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0010__desync_300ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -itsoffset 1.0 -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0010__desync_1000ms.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -i data/clips/B2_sleight_of_hand/B2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/B2_sleight_of_hand/B2_0010__audio_swap.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0010__fps_2.mp4
mkdir -p data/interventions/B2_sleight_of_hand
ffmpeg -y -hide_banner -loglevel error -i data/clips/B2_sleight_of_hand/B2_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/B2_sleight_of_hand/B2_0010__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0001__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0001__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0001__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0001__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0001__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0001__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0001__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0002__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0002__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0002__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0002__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0011.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0002__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0002__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0002__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0003__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0003__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0003__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0003__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0003__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0003__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0003__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0004__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0004__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0004__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0004__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0004__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0004__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0004__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0005__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0005__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0005__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0005__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0005__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0005__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0005__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0006__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0006__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0006__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0006__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0006__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0006__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0006__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0007__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0007__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0007__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0007__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0014.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0007__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0007__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0007__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0008__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0008__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0008__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0008__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0008__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0008__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0008__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0009__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0009__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0009__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0009__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0009__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0009__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0009__fps_5.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -c:v copy -an data/interventions/C1_dice_L1_identifiable/C1_0010__video_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C1_dice_L1_identifiable/C1_0010__audio_only.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -itsoffset 0.3 -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0010__desync_300ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -itsoffset 1.0 -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0010__desync_1000ms.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -i data/clips/C1_dice_L1_identifiable/C1_0018.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C1_dice_L1_identifiable/C1_0010__audio_swap.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0010__fps_2.mp4
mkdir -p data/interventions/C1_dice_L1_identifiable
ffmpeg -y -hide_banner -loglevel error -i data/clips/C1_dice_L1_identifiable/C1_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C1_dice_L1_identifiable/C1_0010__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0001__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0001__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0001__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0001__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -i data/clips/C2_dice_L2_partial/C2_0014.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0001__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0001__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0001__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0002__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0002__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0002__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0002__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -i data/clips/C2_dice_L2_partial/C2_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0002__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0002__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0002__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0003__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0003__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0003__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0003__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -i data/clips/C2_dice_L2_partial/C2_0012.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0003__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0003__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0003__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0004__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0004__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0004__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0004__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0004__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0004__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0004__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0005__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0005__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0005__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0005__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -i data/clips/C2_dice_L2_partial/C2_0017.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0005__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0005__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0005__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0006__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0006__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0006__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0006__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0006__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0006__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0006__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0007__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0007__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0007__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0007__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -i data/clips/C2_dice_L2_partial/C2_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0007__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0007__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0007__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0008__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0008__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0008__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0008__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -i data/clips/C2_dice_L2_partial/C2_0013.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0008__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0008__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0008__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0009__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0009__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0009__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0009__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -i data/clips/C2_dice_L2_partial/C2_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0009__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0009__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0009__fps_5.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -c:v copy -an data/interventions/C2_dice_L2_partial/C2_0010__video_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C2_dice_L2_partial/C2_0010__audio_only.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -itsoffset 0.3 -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0010__desync_300ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -itsoffset 1.0 -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0010__desync_1000ms.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -i data/clips/C2_dice_L2_partial/C2_0016.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C2_dice_L2_partial/C2_0010__audio_swap.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0010__fps_2.mp4
mkdir -p data/interventions/C2_dice_L2_partial
ffmpeg -y -hide_banner -loglevel error -i data/clips/C2_dice_L2_partial/C2_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C2_dice_L2_partial/C2_0010__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0001__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0001__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0001__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0001__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0001__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0001__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0001__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0002__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0002__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0002__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0002__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0013.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0002__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0002__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0002.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0002__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0003__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0003__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0003__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0003__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0013.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0003__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0003__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0003.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0003__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0004__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0004__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0004__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0004__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0020.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0004__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0004__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0004__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0005__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0005__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0005__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0005__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0017.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0005__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0005__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0005.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0005__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0006__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0006__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0006__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0006__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0006__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0006__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0006.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0006__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0007__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0007__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0007__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0007__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0004.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0007__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0007__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0007.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0007__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0008__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0008__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0008__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0008__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0008__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0008__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0008.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0008__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0009__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0009__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0009__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0009__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0016.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0009__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0009__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0009.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0009__fps_5.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -c:v copy -an data/interventions/C3_dice_L3_chaotic/C3_0010__video_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -f lavfi -i color=c=0x808080:s=640x360:r=10 -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v libx264 -pix_fmt yuv420p -c:a copy -shortest data/interventions/C3_dice_L3_chaotic/C3_0010__audio_only.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -itsoffset 0.3 -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0010__desync_300ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -itsoffset 1.0 -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0010__desync_1000ms.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -i data/clips/C3_dice_L3_chaotic/C3_0001.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest data/interventions/C3_dice_L3_chaotic/C3_0010__audio_swap.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -vf fps=2 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0010__fps_2.mp4
mkdir -p data/interventions/C3_dice_L3_chaotic
ffmpeg -y -hide_banner -loglevel error -i data/clips/C3_dice_L3_chaotic/C3_0010.mp4 -vf fps=5 -c:v libx264 -pix_fmt yuv420p -c:a copy data/interventions/C3_dice_L3_chaotic/C3_0010__fps_5.mp4
