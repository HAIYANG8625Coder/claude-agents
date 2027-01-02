# How each platform works

Take a fresh screenshot before clicking by position: the layout moves with the window size. Positions below are offsets, not fixed points. Load the Chrome tools in one ToolSearch call: tabs_context_mcp, navigate, computer, browser_batch, find, javascript_tool, get_page_text, tabs_close_mcp. Open each platform in a new tab and don't mix platforms in one browser_batch.

| Platform | Page | Limit | Success message | Sending tested |
|---|---|---|---|---|
| TikTok | `www.tiktok.com/tiktokstudio/comment` | 150 characters | "Comment posted" | yes, 2027-01-02 |
| Xiaohongshu | `www.rednote.com/notification` | 300 characters | "Comment posted" | yes, 2027-01-02 |
| 视频号 | `channels.weixin.qq.com/platform/interaction/comment` | not known | 已回复 | yes, 2027-01-02 |
| YouTube | `studio.youtube.com` → Community → Comments | not known | not seen yet | **no, only reading** |

X is not covered.

## TikTok
- Wait about 6 s until the list has loaded. A click while it loads can open a viewer's profile.
- Click **Reply** under the comment. The box opens about 33 px lower: click into it, `type`, check the screenshot, click the red arrow. It moves down when the text wraps to another line.
- Work from the bottom of the list up, so the open box doesn't move the comments still to do.
- **After a reload, Studio can hide a new reply.** That doesn't mean it failed. Look on the public video page: Comments tab → "View N replies". Never click there by a remembered position: the tab moves when there is no advert.
- The public page may ask for a puzzle. That is Michael's: report the reply as "sent, not confirmed" and ask him to look on his phone.

## Xiaohongshu
- Always rednote.com, never xiaohongshu.com.
- Open **Comments & Mentions** → **Reply** under the comment → `type` → **Send** once.
- Read back: click the note's thumbnail at the right of the same row; the reply stands under the comment, marked Author. Close the note with the X.
- The website drops line breaks and can't pin a comment.

## 视频号
- Signed out: click 微信快捷登录, then Allow (Michael's instruction, 2027-01-02). A QR code, password or phone code is his.
- The list sits inside a shadow root, so `find` and `read_page` see nothing. After each page load run the whole of `scripts/wechat_comments.js` with javascript_tool, then use:

| Call | What it does |
|---|---|
| `await crLoad()` | loads all comments of the selected video and opens folded replies |
| `crNew('2027/01/01 12:00', '<account name>')` | newer comments by others, `[answered]` where you already replied; results are cut near 1,000 characters, so add a third number to start further down |
| `await crOpen('<exact name>', '<part of the comment>', '<account name>')` | opens the reply box under that one comment; refuses two matches, or a comment already answered |
| `await crSend('<exact name>', '<approved text>')` | checks the person and the text, clicks 评论 once, waits until the reply is in the list |
| `crMine('2027/01/02', '<account name>')` | your replies from that day on, for the read-back |

- Pick the video in the left list by clicking it in a fresh screenshot, wait 3 s, and check the title at the top right. A click before the list has loaded does nothing, and you would read the wrong video.
- Between `crOpen` and `crSend`, enter the text with the `type` action. Setting the value by script doesn't reach the page.
- An error before the click means nothing was sent. "NOT CONFIRMED" means look first.
- Read back: reload, run the helpers again, then `crLoad` and `crMine` for each video.
- The account hangs on his personal WeChat: one reply at a time, no automatic likes or follows.

## YouTube
- The inbox opens with a filter on. Remove it to see every comment, and look in the **Held** list too.
- Replying here has not been done yet. Go slowly the first time, take a screenshot before the send click, then update this section.
