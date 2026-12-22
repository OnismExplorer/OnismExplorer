"""生成主页的全部 SVG。

    pip install -r profile/requirements.txt
    python profile/build.py            # 用 data/live.json 里已有的数据重新出图
    python profile/build.py --fetch    # 先从 GitHub 拉取最新数据（需要 GITHUB_TOKEN）
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import board, hero, passport, route, skyline, ticket  # noqa: E402

LIVE, OUT = HERE / "data/live.json", HERE.parent / "assets"

QUERY = """query($login:String!){user(login:$login){
  contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{name stargazerCount pushedAt}}}}"""


def fetch(cfg):
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": cfg["login"]}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub 返回错误：{body.get('errors')}")
    u = body["data"]["user"]
    days = [{"date": d["date"], "count": d["contributionCount"]}
            for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    want = {x["repo"] for x in cfg["departures"]}
    repos = {r["name"]: {"stars": r["stargazerCount"], "pushed_at": r["pushedAt"]} for r in u["repositories"]["nodes"] if r["name"] in want}
    if want - set(repos):
        raise SystemExit(f"这些仓库不存在或不是公开仓库：{sorted(want - set(repos))}")
    live = {"repos": dict(sorted(repos.items())), "contributions": {"days": days}}
    LIVE.write_text(json.dumps(live, ensure_ascii=False, indent=1) + "\n")


def main():
    cfg = json.loads((HERE / "config.json").read_text())
    if "--fetch" in sys.argv:
        fetch(cfg)
    live = json.loads(LIVE.read_text())
    now = datetime.now(timezone.utc)
    OUT.mkdir(exist_ok=True)
    pages = {}
    for suffix, narrow in (("", False), ("-m", True)):
        pages["hero" + suffix] = hero.build(cfg, narrow)
        pages["board" + suffix] = board.head(narrow)
        for i, it in enumerate(cfg["departures"]):
            pages[f'flight-{it["repo"].lower()}{suffix}'] = board.row(i, it, live["repos"][it["repo"]], narrow, now)
        pages["route" + suffix] = route.build(cfg, narrow)
        if live.get("contributions"):
            pages["skyline" + suffix] = skyline.build(live, narrow)
        pages["passport" + suffix] = passport.build(cfg, narrow)
        pages["ticket" + suffix] = ticket.build(cfg, narrow)
    for name, doc in pages.items():
        (OUT / f"{name}.svg").write_text(doc.render())
    print(f"已生成 {len(pages)} 张图 → {OUT}")


if __name__ == "__main__":
    main()
