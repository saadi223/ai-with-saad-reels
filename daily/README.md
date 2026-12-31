# Daily tools post: how it is made

One post a day for the AI with Saad Instagram (@ai_with_saad) and Facebook page ("Ai with Saad"), in the same design as `posts/claude-video-editor-repos.jpg`.

1. Pick a topic not already in `log.md`: free AI tools, GitHub repos or Claude skills that beginners, creators, students and small businesses in Pakistan can use (video, design, writing, automation, coding, research, freelancing).
2. Research it on the web. Check every repo with `git ls-remote https://github.com/OWNER/REPO HEAD` and take stars from `https://api.github.com/repos/OWNER/REPO` (round to ~12.3k). Never invent a tool, repo, number or claim.
3. Write `spec.json` (12 or 15 items, 3 columns) and run `python3 daily/make_post.py spec.json out`. It must print "fits". Look at `out.png` before posting and fix anything cut off.
4. Write the guide spec and run `python3 daily/make_guide.py guide.json guide.pdf` (must print "fits"). Upload the PDF to the Drive folder "AI with Saad - Free Guides" (id `165Q_QIsanOPrL0g8iOYXDpjCLXZ1d28B`, already public) and share it as anyone with the link.
5. Commit `out.jpg` as `posts/YYYY-MM-DD-slug.jpg`, push, and use `https://raw.githubusercontent.com/saadi223/ai-with-saad-reels/main/posts/YYYY-MM-DD-slug.jpg` as the image URL.
6. Post to Instagram and Facebook with different captions. Every post asks people to comment **LINK**: a Meta Business Suite automation answers "LINK" with the Drive folder link.
7. Add a line to `log.md`.

Brand: deep teal #064653, cream #FCE9C9, beige #F5DDB8, orange #F28C28, Poppins. Language: simple Roman Urdu with English tech terms.
