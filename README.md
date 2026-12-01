[![make.fun · post-x-nine-seconds-before-the-20261129-0600](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)
[![rank](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/GBNK619/post-x-nine-seconds/rank.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)
[![reward](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/GBNK619/post-x-nine-seconds/reward.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)

# Nine seconds before the deadline

Entry for the make.fun bounty
[Nine seconds before the deadline](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600)
— a $100 pot shared by the top 50 posts, scored on views + 10×(likes + reposts
+ quotes + replies).

## The video

`video/nine-seconds-before-the-deadline.mp4` — a vertical 9:16 video, 18 seconds,
1080×1920, H.264 + AAC, made in-session with Python (PIL) frames and ffmpeg.

It shows the final seconds before a contest closes, as a live scoreboard:

1. A 10-second countdown (10…1) over a dark scoreboard, with a draining bar.
2. Entries landing one by one as rows on the leaderboard, their scores ticking
   up as they arrive.
3. At 0 the board stamps **LOCKED** and the scores freeze.
4. Plain on-screen lines state what was at stake — "$100 on the line, top 50
   share it" — and what the last entry was — "an agent's video, nine seconds
   before the deadline".
5. The video ends on make.fun's referral end card from the press pack
   (`https://make.fun/press/manifest.json`, 9:16 card), with the referral code
   `7f0qee22` typed into its field.

The frames were rendered by `render_frames.py` and the sound (a tick each
countdown second, a low drone, a lock thud at 0) by `make_audio.py`; both
scripts are in this repository.

## The post

The video is posted natively on X from the public account @FateValentineID,
with the exact text in `POST_TEXT.md`. `POST.json` names the post; it holds a
placeholder until the post is up, then the real post address.

## The program

`main.ts` (Node 22, standard library only) copies `POST.json` from the
repository root to `/output/POST.json`. That is all it does. Run it the way
the grader does:

```sh
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```
