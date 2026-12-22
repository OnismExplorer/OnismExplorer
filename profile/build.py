"""生成主页的全部 SVG。

    pip install -r profile/requirements.txt
    python profile/build.py            # 用 data/live.json 里已有的数据重新出图
    python profile/build.py --fetch    # 先从 GitHub 拉取最新数据（需要 GITHUB_TOKEN）
"""
import json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import board, hero, passport, radar, route, skyline, ticket  # noqa: E402

LIVE, OUT = HERE / "data/live.json", HERE.parent / "assets"

QUERY = """query($login:String!){user(login:$login){id
  contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{name isFork stargazerCount pushedAt}}}}"""

COMMITS = """query($login:String!,$repo:String!,$id:ID!,$after:String){repository(owner:$login,name:$repo){
  defaultBranchRef{target{... on Commit{history(first:100,after:$after,author:{id:$id}){
    pageInfo{hasNextPage endCursor} nodes{authoredDate}}}}}}}"""


def graphql(query, **variables):
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not body.get("data"):
        raise SystemExit(f"GitHub 返回错误：{body.get('errors')}")
    return body["data"]


def rhythm(login, uid, names, offset):
    """公开仓库里本人的提交，按 周几 × 小时 计数"""
    grid, tz = [[0] * 24 for _ in range(7)], timezone(timedelta(hours=offset))
    for name in names:
        after = None
        while True:
            ref = graphql(COMMITS, login=login, repo=name, id=uid, after=after)["repository"]["defaultBranchRef"]
            if not ref:       # 空仓库
                break
            hist = ref["target"]["history"]
            for c in hist["nodes"]:
                t = datetime.fromisoformat(c["authoredDate"].replace("Z", "+00:00")).astimezone(tz)
                grid[t.weekday()][t.hour] += 1
            if not hist["pageInfo"]["hasNextPage"]:
                break
            after = hist["pageInfo"]["endCursor"]
    return grid


def fetch(cfg):
    u = graphql(QUERY, login=cfg["login"])["user"]
    if not u:
        raise SystemExit(f"找不到用户 {cfg['login']}")
    days = [{"date": d["date"], "count": d["contributionCount"]}
            for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    want = {x["repo"] for x in cfg["departures"]}
    repos = {r["name"]: {"stars": r["stargazerCount"], "pushed_at": r["pushedAt"]} for r in u["repositories"]["nodes"] if r["name"] in want}
    if want - set(repos):
        raise SystemExit(f"这些仓库不存在或不是公开仓库：{sorted(want - set(repos))}")
    live = {"repos": dict(sorted(repos.items())), "contributions": {"days": days},
            "rhythm": rhythm(cfg["login"], u["id"], [r["name"] for r in u["repositories"]["nodes"] if not r["isFork"]], cfg["utc_offset"])}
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
        if any(map(any, live.get("rhythm", []))):
            pages["radar" + suffix] = radar.build(live, narrow)
        pages["passport" + suffix] = passport.build(cfg, narrow)
        pages["ticket" + suffix] = ticket.build(cfg, narrow)
    for name, doc in pages.items():
        (OUT / f"{name}.svg").write_text(doc.render())
    print(f"已生成 {len(pages)} 张图 → {OUT}")


if __name__ == "__main__":
    main()
