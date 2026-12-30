"""Publish the "Publish post" issue form to LinkedIn through the official Share on LinkedIn API.
Prints the link of the new post. Needs the LINKEDIN_TOKEN secret (openid, profile, w_member_social)."""
import json, os, re, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from posts import fields

API = os.environ.get("LINKEDIN_API", "https://api.linkedin.com")
NEW_TOKEN = "Naya token banao: https://www.linkedin.com/developers/tools/oauth/token-generator (openid, profile, w_member_social). Phir GitHub par Settings > Secrets and variables > Actions mein LINKEDIN_TOKEN update karo aur form dobara bharo."


def call(path, token, data=None):
    req = urllib.request.Request(API + path, data=json.dumps(data).encode() if data else None, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json", "X-Restli-Protocol-Version": "2.0.0"})
    return urllib.request.urlopen(req, timeout=30)


def main():
    token = os.environ.get("LINKEDIN_TOKEN", "").strip()
    if not token:
        sys.exit("Kuch post nahi hua. LinkedIn abhi connect nahi hai. " + NEW_TOKEN)
    if os.environ.get("RUN_ATTEMPT", "1") != "1":
        sys.exit("Dobara run karne par post do baar chali jaati, isliye roka. Naya form bharo.")
    text = fields(json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))["issue"]["body"] or "").get("Post text", "")
    if not text:
        sys.exit("Kuch post nahi hua. Post text khaali hai.")
    if re.search(r"!\[[^\]]*\]\(|<img\s|user-attachments/", text):
        sys.exit("Kuch post nahi hua. Yahan se sirf text jaata hai. Photo wali post LinkedIn par daalo, phir 'LinkedIn post' form mein uska link do.")
    if len(text) > 3000:
        sys.exit(f"Kuch post nahi hua. Text {len(text)} characters ka hai, LinkedIn ki limit 3000 hai.")
    try:
        me = json.load(call("/v2/userinfo", token))["sub"]
    except urllib.error.HTTPError as e:
        sys.exit(f"Kuch post nahi hua. LinkedIn ne token nahi maana ({e.code}), shayad 60 din poore ho gaye. " + NEW_TOKEN)
    except (urllib.error.URLError, TimeoutError, KeyError):
        sys.exit("Kuch post nahi hua. LinkedIn se jawab nahi mila. Thodi der baad form dobara bharo.")
    try:
        r = call("/v2/ugcPosts", token, {
            "author": f"urn:li:person:{me}", "lifecycleState": "PUBLISHED",
            "specificContent": {"com.linkedin.ugc.ShareContent": {"shareCommentary": {"text": text}, "shareMediaCategory": "NONE"}},
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}})
        urn = r.headers.get("X-RestLi-Id") or json.load(r).get("id", "")
    except urllib.error.HTTPError as e:
        sys.exit(f"Post nahi hui. LinkedIn ne mana kiya ({e.code}): {e.read().decode(errors='replace')[:300]}")
    except (urllib.error.URLError, TimeoutError):
        sys.exit("LinkedIn se jawab nahi mila. Dobara bharne se pehle LinkedIn par dekh lo ki post chali to nahi gayi.")
    print(f"https://www.linkedin.com/feed/update/{urn}/")


if __name__ == "__main__":
    main()
