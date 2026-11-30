import os
import re
import json
import urllib.request

USERNAME = "MaxMiksa"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def gh_get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "MaxMiksa-Profile-Updater",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))

def fmt_num(n):
    if n >= 1000:
        return f"{n/1000:.1f}k"
    return str(n)

def main():
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = []
    page = 1
    while True:
        batch = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}")
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    total_stars = sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork"))
    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)

    replacements = {
        "stars_data": f" {fmt_num(total_stars)}",
        "repos_data": f" {public_repos}",
        "followers_data": f" {followers}",
    }

    for fname in ("assets/terminal-dark.svg", "assets/terminal-light.svg"):
        if not os.path.exists(fname):
            continue
        with open(fname, "r", encoding="utf-8") as f:
            content = f.read()
        for elem_id, new_val in replacements.items():
            content = re.sub(
                rf'(id="{elem_id}"[^>]*>)[^<]*(</tspan>)',
                rf'\g<1>{new_val}\g<2>',
                content,
            )
        with open(fname, "w", encoding="utf-8") as f:
            f.write(content)
    print("Updated SVGs:", replacements)

if __name__ == "__main__":
    main()
