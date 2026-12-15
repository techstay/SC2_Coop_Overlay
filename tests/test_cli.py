"""Tests for the agent-friendly CLI parser, formatting helpers, and summary schema."""

from __future__ import annotations

from sc2_coop_overlay.cli import _build_aggregate, _format_duration, _render_recent_markdown, build_parser


def test_cli_subcommands_parse():
    parser = build_parser()

    args_recent = parser.parse_args(["recent", "-n", "3", "--format", "markdown"])
    assert args_recent.command == "recent"
    assert args_recent.limit == 3
    assert args_recent.format == "markdown"

    args_analyze = parser.parse_args(["analyze", "--latest", "--include-series"])
    assert args_analyze.command == "analyze"
    assert args_analyze.latest is True
    assert args_analyze.include_series is True

    args_render = parser.parse_args(["render", "--latest", "-o", "out.png", "--lang", "zh_CN", "--no-charts"])
    assert args_render.command == "render"
    assert args_render.output == "out.png"
    assert args_render.lang == "zh_CN"
    assert args_render.no_charts is True

    args_stats = parser.parse_args(["stats", "-n", "20", "--format", "markdown"])
    assert args_stats.command == "stats"
    assert args_stats.limit == 20
    assert args_stats.format == "markdown"


def test_aggregate_and_markdown_rendering():
    games = [
        {
            "played_at": "2026-12-16T04:34:02",
            "map": "Chain of Ascension",
            "result": "Victory",
            "difficulty": "Brutal",
            "duration_seconds": 931.0,
            "duration": _format_duration(931.0),
            "players": [
                {"name": "P1", "commander": "Stukov", "prestige": "Lord of the Horde", "kills": 294, "kill_share_pct": 56.1, "apm": 38},
                {"name": "P2", "commander": "Mengsk", "prestige": "Merchant of Death", "kills": 230, "kill_share_pct": 43.9, "apm": 60},
            ],
        }
    ]
    agg = _build_aggregate(games)
    assert agg["total_games"] == 1
    assert agg["winrate_pct"] == 100.0

    md = _render_recent_markdown({"summary": agg, "games": games}, lang="en")
    assert "Chain of Ascension" in md
    assert "Stukov (Lord of the Horde)" in md

    md_zh = _render_recent_markdown({"summary": agg, "games": games}, lang="zh_CN")
    assert "升格之链" in md_zh
    assert "斯托科夫 (尸群领主)" in md_zh
