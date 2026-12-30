# Ayush Yadav, portfolio site

Single-page portfolio. Plain HTML, no build step. Live at https://ayushyadav168.github.io/

- `index.html`: the whole site, including light, dark and auto themes, the live models and the message form
- `resume/Ayush-Yadav-Resume.pdf`: the one resume linked from the page. Replace it with the same filename to update.
- `404.html`: shown for old links, and points to the resume and the portfolio
- `share.png`: preview image used when the link is shared on LinkedIn or WhatsApp
- `fonts/`: Schibsted Grotesk (SIL Open Font License)

## Adding a LinkedIn post

Open [the LinkedIn post form](https://github.com/Ayushyadav168/Ayushyadav168.github.io/issues/new?template=linkedin-post.yml), paste the post link and text, and submit. A GitHub Action adds it to `posts.json`, rebuilds the list in `index.html`, replies on the issue and closes it. The site shows the six newest. The same form removes a post. Only the repo owner's submissions are used.

## Publishing to LinkedIn and the site together

[The publish form](https://github.com/Ayushyadav168/Ayushyadav168.github.io/issues/new?template=publish-post.yml) posts text to LinkedIn through its official API and adds the same post here. It needs a `LINKEDIN_TOKEN` Actions secret, made in the LinkedIn [token generator](https://www.linkedin.com/developers/tools/oauth/token-generator) with `openid`, `profile` and `w_member_social`. The token lasts about 60 days.
