# Topic 1: app recording shot plan

Folder: `~/Documents/练习/Downloads-copy` (41 invented files). Untouched copy for checking afterwards: `app-recording-original/`.
App: Claude desktop, Code tab, new session, Local, folder 练习, Manual mode. Messages: the four in `prompts.json`, word for word.

| Clip | What is recorded | Replaces the picture on card | Time in the lesson | Length |
|---|---|---|---|---|
| A | Click Code in the sidebar | 三步装好 (second half) | 2:09 | 12 s |
| B | Choose Local, open 练习 | 告诉它在哪里干活 | 2:41 | 11 s |
| C | Open the permission menu, choose Manual | 权限模式 (last part; the table stays first) | 2:53 | 24 s |
| D | A real permission question, then approve | 它问你的时候，看两样 | 3:17 | 10 s |
| E | Type and send message 1 | 第一句话 | 3:46 | 15 s |
| F | Finder: the messy folder, then sorted | 第三句话：整理吧 | 5:36 | 10 s |

Rules
- Record only the Claude window and the practice folder. Cut the session list out of every frame before it goes in the video.
- Before use, look at frames from every clip for names, email, other sessions and notifications.
- The voice keeps the numbers of the first run (16 s, 41 s, 3 s, 16 s, 77 s, 196 lines). Every clip is labelled 「另一次真实录制，过程已加速」 so the two runs are not mixed up.
- After recording, check the result against `app-recording-original/`.
- No new voice is needed. Clips replace pictures, so the lesson stays 8:33.

## Who records (2026-12-24)
Michael records. Claude cannot be given control of the Claude app, and must not approve its permission prompts.

One take, no cutting, mistakes are fine:
1. Do Not Disturb on. Press Cmd+Shift+5, choose Record Entire Screen, press Record.
2. Finder: open Documents > 练习 > Downloads-copy, wait 3 seconds.
3. Claude app: click Code, start a new session, choose Local, open the folder 练习.
4. Open the permission menu, wait 2 seconds, choose Manual.
5. Send the four messages below one at a time. Read each permission question for 2 seconds, then approve it if it only touches 练习.
6. Finder: show Downloads-copy again, wait 3 seconds. Stop the recording.

Message 1:
```text
Downloads-copy 是一个很乱的下载文件夹，里面是示例文件。先别动任何文件，看一看，用大白话告诉我：里面有什么，你打算怎么整理。
```
Message 2:
```text
就按这个来。写一个小工具 sort.py，要求：默认只预览，我加 --go 才真的移动；不删除、不覆盖，重名就加编号；没下载完的文件和已有的文件夹不要动；移动了什么写进一张清单；加 --undo 能全部放回去。写好后，先跑一次预览给我看，不要真的移动。
```
Message 3:
```text
预览没问题，真的整理吧。整理完用两三句话告诉我结果。
```
Message 4:
```text
我想确认撤销能用：先全部放回去，检查和整理前是不是一样，再重新整理好。用两三句话告诉我结果。
```
