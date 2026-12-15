"""Agent-friendly CLI for StarCraft II Co-op Overlay.

Subcommands:
  - `gui` (default when no subcommand is given): launch the PyQt6 desktop app
  - `recent`: analyze the most recent Co-op replays and output structured JSON or Markdown
  - `analyze`: deeply analyze a single replay file (or `--latest`)
  - `render`: render the post-game overlay + Chart.js v4 graphs into a PNG screenshot
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from sc2_coop_overlay import __version__
from sc2_coop_overlay.core import helpers as HF
from sc2_coop_overlay.core.i18n import resolve_language, translate_text
from sc2_coop_overlay.replay.analysis import parse_and_analyse_replay
from sc2_coop_overlay.services.overlay_server import find_names_and_handles, find_replays


def _format_duration(seconds: float | int) -> str:
    total = max(0, int(round(seconds)))
    mins, secs = divmod(total, 60)
    return f"{mins}:{secs:02d}"


def _discover_replays(account_dir: str | None = None) -> tuple[list[str], set[str]]:
    """Return all local `.SC2Replay` paths sorted newest-first plus detected player handles."""
    acc = HF.get_account_dir(account_dir)
    if not acc or not os.path.isdir(acc):
        return [], set()

    handles, _ = find_names_and_handles(acc)
    replays = list(find_replays(acc))
    replays.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return replays, handles


def _summarize_replay(replay_path: str, data: dict[str, Any], *, include_series: bool = False) -> dict[str, Any]:
    """Convert raw `parse_and_analyse_replay` dict into a clean agent-friendly schema."""
    length_sec = data.get("length", 0) or 0
    mtime = os.path.getmtime(replay_path) if os.path.isfile(replay_path) else None
    played_at = datetime.fromtimestamp(mtime).isoformat(timespec="seconds") if mtime else None

    main_kills = data.get("mainkills", 0) or 0
    ally_kills = data.get("allykills", 0) or 0
    total_kills = main_kills + ally_kills

    summary: dict[str, Any] = {
        "file": os.path.abspath(replay_path),
        "played_at": played_at,
        "map": data.get("map_name") or "Unknown",
        "result": data.get("result") or "Unknown",
        "difficulty": data.get("difficulty") or "Unknown",
        "duration_seconds": round(float(length_sec), 1),
        "duration": _format_duration(length_sec),
        "mutators": data.get("mutators") or [],
        "enemy_comp": data.get("comp") or "",
        "players": [
            {
                "role": "main",
                "name": data.get("main") or "",
                "commander": data.get("mainCommander") or "",
                "prestige": data.get("mainPrestige") or "",
                "level": data.get("mainCommanderLevel") or 0,
                "kills": main_kills,
                "kill_share_pct": round(100.0 * main_kills / total_kills, 1) if total_kills else 0.0,
                "apm": data.get("mainAPM") or 0,
                "masteries": data.get("mainMasteries") or [],
            },
            {
                "role": "ally",
                "name": data.get("ally") or "",
                "commander": data.get("allyCommander") or "",
                "prestige": data.get("allyPrestige") or "",
                "level": data.get("allyCommanderLevel") or 0,
                "kills": ally_kills,
                "kill_share_pct": round(100.0 * ally_kills / total_kills, 1) if total_kills else 0.0,
                "apm": data.get("allyAPM") or 0,
                "masteries": data.get("allyMasteries") or [],
            },
        ],
    }

    if include_series:
        summary["replaydata"] = data.get("replaydata", {})
        summary["main_icons"] = data.get("mainIcons", {})
        summary["ally_icons"] = data.get("allyIcons", {})
        summary["main_units"] = data.get("mainUnits", {})
        summary["ally_units"] = data.get("allyUnits", {})
        summary["amon_units"] = data.get("amonUnits", {})

    return summary


def _build_aggregate(games: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(games)
    wins = sum(1 for g in games if g["result"] == "Victory")
    avg_len = round(sum(g["duration_seconds"] for g in games) / total, 1) if total else 0.0
    commanders = Counter(g["players"][0]["commander"] for g in games if g["players"][0]["commander"])
    maps = Counter(g["map"] for g in games if g["map"])
    return {
        "total_games": total,
        "wins": wins,
        "losses": total - wins,
        "winrate_pct": round(100.0 * wins / total, 1) if total else 0.0,
        "avg_duration": _format_duration(avg_len),
        "avg_duration_seconds": avg_len,
        "top_commanders": [{"commander": k, "games": v} for k, v in commanders.most_common(5)],
        "top_maps": [{"map": k, "games": v} for k, v in maps.most_common(5)],
    }


def _render_recent_markdown(payload: dict[str, Any], lang: str = "en") -> str:
    agg = payload["summary"]
    is_zh = resolve_language(lang) == "zh_CN"
    t = (lambda s: translate_text(s, "zh_CN")) if is_zh else (lambda s: s)

    if is_zh:
        lines = [
            f"## 近期《星际争霸 II》合作模式战绩（共 {agg['total_games']} 场）",
            "",
            f"- **总胜率**：{agg['wins']} 胜 / {agg['losses']} 负（{agg['winrate_pct']}%）",
            f"- **平均时长**：{agg['avg_duration']}",
            "",
            "| 时间 | 地图 | 结果 | 难度 | 时长 | 指挥官（威望） | 击杀（占比） | APM | 队友 |",
            "| :--- | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |",
        ]
    else:
        lines = [
            f"## Recent StarCraft II Co-op Matches ({agg['total_games']} games)",
            "",
            f"- **Winrate**: {agg['wins']}W / {agg['losses']}L ({agg['winrate_pct']}%)",
            f"- **Average Duration**: {agg['avg_duration']}",
            "",
            "| Played At | Map | Result | Difficulty | Duration | Commander | Kills (Share) | APM | Ally |",
            "| :--- | :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |",
        ]
    for g in payload["games"]:
        p1, p2 = g["players"][0], g["players"][1]
        p1_cmd = f"{t(p1['commander'])} ({t(p1['prestige'])})" if p1["prestige"] else t(p1["commander"])
        p2_cmd = f"{p2['name']} / {t(p2['commander'])}" if p2["commander"] else p2["name"]
        lines.append(
            f"| {g['played_at'] or '-'} | {t(g['map'])} | {t(g['result'])} | {t(g['difficulty'])} | "
            f"{g['duration']} | {p1_cmd} | {p1['kills']} ({p1['kill_share_pct']}%) | {p1['apm']} | {p2_cmd} |"
        )
    return "\n".join(lines)


def _render_single_markdown(g: dict[str, Any], lang: str = "en") -> str:
    p1, p2 = g["players"][0], g["players"][1]
    is_zh = resolve_language(lang) == "zh_CN"
    t = (lambda s: translate_text(s, "zh_CN")) if is_zh else (lambda s: s)

    if is_zh:
        lines = [
            f"## {t(g['map'])} — {t(g['result'])}（{t(g['difficulty'])}，{g['duration']}）",
            "",
            f"- **对局时间**：{g['played_at'] or '-'}",
            f"- **埃蒙兵种组合**：{t(g['enemy_comp']) if g['enemy_comp'] else '未知'}",
            f"- **突变因子**：{', '.join(g['mutators']) if g['mutators'] else '无'}",
            "",
            "| 角色 | 玩家 | 指挥官 | 威望 | 击杀 | 击杀占比 | APM |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
            f"| 主视角 | {p1['name']} | {t(p1['commander'])} | {t(p1['prestige']) if p1['prestige'] else '-'} | {p1['kills']} | {p1['kill_share_pct']}% | {p1['apm']} |",
            f"| 队友 | {p2['name']} | {t(p2['commander'])} | {t(p2['prestige']) if p2['prestige'] else '-'} | {p2['kills']} | {p2['kill_share_pct']}% | {p2['apm']} |",
        ]
    else:
        lines = [
            f"## {g['map']} — {g['result']} ({g['difficulty']}, {g['duration']})",
            "",
            f"- **Played At**: {g['played_at'] or '-'}",
            f"- **Enemy Composition**: {g['enemy_comp'] or 'Unknown'}",
            f"- **Mutators**: {', '.join(g['mutators']) if g['mutators'] else 'None'}",
            "",
            "| Role | Player | Commander | Prestige | Kills | Kill Share | APM |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
            f"| Main | {p1['name']} | {p1['commander']} | {p1['prestige'] or '-'} | {p1['kills']} | {p1['kill_share_pct']}% | {p1['apm']} |",
            f"| Ally | {p2['name']} | {p2['commander']} | {p2['prestige'] or '-'} | {p2['kills']} | {p2['kill_share_pct']}% | {p2['apm']} |",
        ]
    return "\n".join(lines)


def _find_latest_coop_replay(account_dir: str | None = None, max_scan: int = 30) -> tuple[str, dict[str, Any]]:
    replays, handles = _discover_replays(account_dir)
    if not replays:
        raise FileNotFoundError("No StarCraft II replay files found in local account directory.")

    for replay_path in replays[:max_scan]:
        parsed = parse_and_analyse_replay(replay_path, handles)
        if isinstance(parsed, dict) and parsed.get("map_name") and parsed.get("mainCommander"):
            return replay_path, parsed

    raise RuntimeError(f"Scanned {min(len(replays), max_scan)} recent replays but found no valid Co-op match.")


def cmd_recent(args: argparse.Namespace) -> int:
    replays, handles = _discover_replays(args.account_dir)
    games: list[dict[str, Any]] = []
    scanned = 0
    max_scan = max(args.limit * 4, 20)

    for replay_path in replays:
        if len(games) >= args.limit or scanned >= max_scan:
            break
        scanned += 1
        try:
            parsed = parse_and_analyse_replay(replay_path, handles)
        except Exception:
            continue
        if isinstance(parsed, dict) and parsed.get("map_name") and parsed.get("mainCommander"):
            games.append(_summarize_replay(replay_path, parsed))

    payload = {
        "ok": True,
        "version": __version__,
        "summary": _build_aggregate(games),
        "games": games,
    }
    if args.format == "markdown":
        print(_render_recent_markdown(payload, lang=args.lang))
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    if args.replay:
        replay_path = str(Path(args.replay).resolve())
        _, handles = _discover_replays(args.account_dir)
        parsed = parse_and_analyse_replay(replay_path, handles)
        if not isinstance(parsed, dict) or len(parsed) <= 1:
            print(json.dumps({"ok": False, "error": f"Failed to parse Co-op replay: {replay_path}"}, ensure_ascii=False))
            return 1
    else:
        replay_path, parsed = _find_latest_coop_replay(args.account_dir)

    summary = _summarize_replay(replay_path, parsed, include_series=args.include_series)
    if args.format == "markdown":
        print(_render_single_markdown(summary, lang=args.lang))
    else:
        print(json.dumps({"ok": True, "game": summary}, ensure_ascii=False, indent=2))
    return 0


def _build_career_stats(games: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute commander, map, and mutator career statistics across analyzed Co-op matches."""
    agg = _build_aggregate(games)
    cmd_buckets: dict[str, list[dict[str, Any]]] = {}
    map_buckets: dict[str, list[dict[str, Any]]] = {}
    mutator_counts: Counter[str] = Counter()
    mut_games = 0
    mut_wins = 0

    for g in games:
        p1 = g["players"][0]
        cmd = p1.get("commander") or "Unknown"
        cmd_buckets.setdefault(cmd, []).append(g)
        map_buckets.setdefault(g["map"], []).append(g)
        if g["mutators"]:
            mut_games += 1
            if g["result"] == "Victory":
                mut_wins += 1
            for m in g["mutators"]:
                mutator_counts[m] += 1

    commander_stats = []
    for cmd, items in sorted(cmd_buckets.items(), key=lambda kv: len(kv[1]), reverse=True):
        w = sum(1 for x in items if x["result"] == "Victory")
        avg_share = round(sum(x["players"][0]["kill_share_pct"] for x in items) / len(items), 1)
        avg_apm = round(sum(x["players"][0]["apm"] for x in items) / len(items), 1)
        commander_stats.append(
            {
                "commander": cmd,
                "games": len(items),
                "wins": w,
                "winrate_pct": round(100.0 * w / len(items), 1),
                "avg_kill_share_pct": avg_share,
                "avg_apm": avg_apm,
            }
        )

    map_stats = []
    for mp, items in sorted(map_buckets.items(), key=lambda kv: len(kv[1]), reverse=True):
        w = sum(1 for x in items if x["result"] == "Victory")
        avg_sec = sum(x["duration_seconds"] for x in items) / len(items)
        map_stats.append(
            {
                "map": mp,
                "games": len(items),
                "wins": w,
                "winrate_pct": round(100.0 * w / len(items), 1),
                "avg_duration": _format_duration(avg_sec),
            }
        )

    return {
        "overall": agg,
        "commanders": commander_stats,
        "maps": map_stats,
        "mutations": {
            "games": mut_games,
            "wins": mut_wins,
            "winrate_pct": round(100.0 * mut_wins / mut_games, 1) if mut_games else 0.0,
            "top_mutators": [{"mutator": k, "games": v} for k, v in mutator_counts.most_common(10)],
        },
    }


def _render_stats_markdown(payload: dict[str, Any], lang: str = "en") -> str:
    st = payload["stats"]
    ov = st["overall"]
    is_zh = resolve_language(lang) == "zh_CN"
    t = (lambda s: translate_text(s, "zh_CN")) if is_zh else (lambda s: s)

    if is_zh:
        lines = [
            f"## 《星际争霸 II》合作模式生涯统计（共 {ov['total_games']} 场）",
            "",
            f"- **总胜率**：{ov['wins']} 胜 / {ov['losses']} 负（{ov['winrate_pct']}%）",
            f"- **平均时长**：{ov['avg_duration']}",
            f"- **突变对局**：{st['mutations']['games']} 场（胜率 {st['mutations']['winrate_pct']}%）",
            "",
            "### 指挥官统计",
            "| 指挥官 | 场次 | 胜场 | 胜率 | 平均击杀占比 | 平均 APM |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
    else:
        lines = [
            f"## StarCraft II Co-op Career Summary ({ov['total_games']} games)",
            "",
            f"- **Winrate**: {ov['wins']}W / {ov['losses']}L ({ov['winrate_pct']}%)",
            f"- **Average Duration**: {ov['avg_duration']}",
            f"- **Mutation Games**: {st['mutations']['games']} ({st['mutations']['winrate_pct']}% WR)",
            "",
            "### Commanders",
            "| Commander | Games | Wins | Winrate | Avg Kill Share | Avg APM |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
    for c in st["commanders"]:
        lines.append(
            f"| {t(c['commander'])} | {c['games']} | {c['wins']} | {c['winrate_pct']}% | "
            f"{c['avg_kill_share_pct']}% | {c['avg_apm']} |"
        )
    if is_zh:
        lines.extend(
            [
                "",
                "### 地图统计",
                "| 地图 | 场次 | 胜场 | 胜率 | 平均时长 |",
                "| :--- | :---: | :---: | :---: | :---: |",
            ]
        )
    else:
        lines.extend(
            [
                "",
                "### Maps",
                "| Map | Games | Wins | Winrate | Avg Duration |",
                "| :--- | :---: | :---: | :---: | :---: |",
            ]
        )
    for m in st["maps"]:
        lines.append(f"| {t(m['map'])} | {m['games']} | {m['wins']} | {m['winrate_pct']}% | {m['avg_duration']} |")
    return "\n".join(lines)


def cmd_stats(args: argparse.Namespace) -> int:
    replays, handles = _discover_replays(args.account_dir)
    games: list[dict[str, Any]] = []
    limit = None if args.all else args.limit
    max_scan = len(replays) if args.all else max(args.limit * 4, 40)

    for replay_path in replays[:max_scan]:
        if limit is not None and len(games) >= limit:
            break
        try:
            parsed = parse_and_analyse_replay(replay_path, handles)
        except Exception:
            continue
        if isinstance(parsed, dict) and parsed.get("map_name") and parsed.get("mainCommander"):
            games.append(_summarize_replay(replay_path, parsed))

    payload = {
        "ok": True,
        "version": __version__,
        "stats": _build_career_stats(games),
    }
    if args.format == "markdown":
        print(_render_stats_markdown(payload, lang=args.lang))
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    from sc2_coop_overlay.services.renderer import render_replay_to_png

    if args.replay:
        replay_path = str(Path(args.replay).resolve())
        _, handles = _discover_replays(args.account_dir)
        parsed = parse_and_analyse_replay(replay_path, handles)
        if not isinstance(parsed, dict) or len(parsed) <= 1:
            print(json.dumps({"ok": False, "error": f"Failed to parse Co-op replay: {replay_path}"}, ensure_ascii=False))
            return 1
    else:
        replay_path, parsed = _find_latest_coop_replay(args.account_dir)

    output_path = Path(args.output) if args.output else Path.cwd() / f"sc2_overlay_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    rendered = render_replay_to_png(
        parsed,
        output_path,
        show_charts=not args.no_charts,
        language=args.lang,
        width=args.width,
        height=args.height,
    )
    summary = _summarize_replay(replay_path, parsed)
    result = {
        "ok": True,
        "output": str(rendered),
        "game": summary,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sc2-coop-overlay",
        description="StarCraft II Co-op Overlay desktop app and Agent-friendly replay analysis CLI.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command")

    # gui
    subparsers.add_parser("gui", help="Launch the PyQt6 desktop overlay application (default)")

    # recent
    p_recent = subparsers.add_parser("recent", help="Analyze recent Co-op replays for agents or terminal viewing")
    p_recent.add_argument("-n", "--limit", type=int, default=5, help="Number of recent Co-op games to include (default: 5)")
    p_recent.add_argument("--account-dir", type=str, default=None, help="Optional StarCraft II Accounts directory path")
    p_recent.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format (default: json)")
    p_recent.add_argument("--lang", choices=["auto", "en", "zh_CN"], default="auto", help="Display language for Markdown output (default: auto)")
    p_recent.set_defaults(func=cmd_recent)

    # analyze
    p_analyze = subparsers.add_parser("analyze", help="Analyze a single Co-op replay (or --latest)")
    p_analyze.add_argument("replay", nargs="?", default=None, help="Path to a .SC2Replay file (omit to use latest)")
    p_analyze.add_argument("--latest", action="store_true", help="Automatically analyze the latest Co-op replay")
    p_analyze.add_argument("--account-dir", type=str, default=None, help="Optional StarCraft II Accounts directory path")
    p_analyze.add_argument("--include-series", action="store_true", help="Include time-series chart arrays and unit breakdowns")
    p_analyze.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format (default: json)")
    p_analyze.add_argument("--lang", choices=["auto", "en", "zh_CN"], default="auto", help="Display language for Markdown output (default: auto)")
    p_analyze.set_defaults(func=cmd_analyze)

    # stats
    p_stats = subparsers.add_parser("stats", help="Compute career statistics across recent or all Co-op replays")
    p_stats.add_argument("-n", "--limit", type=int, default=30, help="Number of recent Co-op games to aggregate (default: 30)")
    p_stats.add_argument("--all", action="store_true", help="Scan all local Co-op replays instead of limiting to -n")
    p_stats.add_argument("--account-dir", type=str, default=None, help="Optional StarCraft II Accounts directory path")
    p_stats.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format (default: json)")
    p_stats.add_argument("--lang", choices=["auto", "en", "zh_CN"], default="auto", help="Display language for Markdown output (default: auto)")
    p_stats.set_defaults(func=cmd_stats)

    # render
    p_render = subparsers.add_parser("render", help="Render post-game overlay and Chart.js v4 graphs to a PNG image")
    p_render.add_argument("replay", nargs="?", default=None, help="Path to a .SC2Replay file (omit to use latest)")
    p_render.add_argument("--latest", action="store_true", help="Automatically render the latest Co-op replay")
    p_render.add_argument("--account-dir", type=str, default=None, help="Optional StarCraft II Accounts directory path")
    p_render.add_argument("-o", "--output", type=str, default=None, help="Output PNG file path")
    p_render.add_argument("--lang", choices=["auto", "en", "zh_CN"], default="auto", help="Overlay render language (default: auto)")
    p_render.add_argument("--no-charts", action="store_true", help="Hide Chart.js graphs and render stats panel only")
    p_render.add_argument("--width", type=int, default=1440, help="Viewport width in pixels (default: 1440)")
    p_render.add_argument("--height", type=int, default=1080, help="Viewport height in pixels (default: 1080)")
    p_render.set_defaults(func=cmd_render)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command in (None, "gui"):
        from sc2_coop_overlay.ui.main_window import main as gui_main

        return gui_main()

    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
