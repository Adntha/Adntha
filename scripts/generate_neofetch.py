import json
import os
import urllib.request
from collections import Counter

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
USERNAME = os.environ["GITHUB_USER"]

# ==========================================
# KONFIGURASI PROFIL (Sesuaikan di sini)
# ==========================================
PROFILE_INFO = {
    "role": "Information Systems Student",
    "focus": "Data Science, Analytics & Backend",
    "stack": "Python, Pandas, NumPy, SQL, Git",
    "status": "Open for Internships, Freelance & OSS",
}

ASCII_ART = [
    "       .---.        ",
    "      /     \\       ",
    "      \\.@-@./       ",
    "      /`\\_/`\\       ",
    "     //  _  \\\\      ",
    "    | \\     )|_     ",
    "   /`\\_`>  <_/ \\    ",
    "   \\__/'---'\\__/    ",
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "border": "#30363d",
        "text": "#c9d1d9",
        "key": "#58a6ff",
        "ascii": "#3fb950",
        "muted": "#8b949e",
    },
    "light": {
        "bg": "#ffffff",
        "border": "#d0d7de",
        "text": "#24292f",
        "key": "#0969da",
        "ascii": "#1a7f37",
        "muted": "#57606a",
    },
}


def fetch_github_stats(username: str) -> dict:
    """Menarik metrik GitHub menggunakan GraphQL API."""
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            stargazerCount
            primaryLanguage {
              name
            }
          }
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Dynamic-Neofetch-Generator",
        },
    )

    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    user = data["data"]["user"]
    repos = user["repositories"]["nodes"]
    total_repos = user["repositories"]["totalCount"]
    total_stars = sum(r["stargazerCount"] for r in repos)
    total_contributions = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]

    langs = Counter(
        r["primaryLanguage"]["name"]
        for r in repos
        if r.get("primaryLanguage")
    )
    top_langs = ", ".join(lang for lang, _ in langs.most_common(3)) or "N/A"

    return {
        "repos": total_repos,
        "stars": total_stars,
        "contributions": total_contributions,
        "top_langs": top_langs,
    }


def escape_xml(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def render_svg(stats: dict, theme: dict) -> str:
    """Merender tampilan Neofetch dalam format SVG."""
    info_lines = [
        ("Role", PROFILE_INFO["role"]),
        ("Focus", PROFILE_INFO["focus"]),
        ("Stack", PROFILE_INFO["stack"]),
        ("Status", PROFILE_INFO["status"]),
        ("divider", ""),
        ("Repos", f"{stats['repos']} public"),
        ("Stars", f"{stats['stars']} earned"),
        ("Contribs (1Y)", f"{stats['contributions']} commits/PRs"),
        ("Top Langs", stats["top_langs"]),
    ]

    ascii_svg = []
    for i, line in enumerate(ASCII_ART):
        y = 75 + (i * 22)
        ascii_svg.append(
            f'<text x="35" y="{y}" fill="{theme["ascii"]}" xml:space="preserve">{escape_xml(line)}</text>'
        )

    info_svg = [
        f'<text x="270" y="55" fill="{theme["key"]}" font-weight="bold">{escape_xml(USERNAME)}@github</text>',
        f'<text x="270" y="72" fill="{theme["muted"]}">{"-" * (len(USERNAME) + 7)}</text>',
    ]

    y = 98
    for key, val in info_lines:
        if key == "divider":
            y += 8
            continue
        info_svg.append(
            f'<text x="270" y="{y}">'
            f'<tspan fill="{theme["key"]}" font-weight="bold">{escape_xml(key)}: </tspan>'
            f'<tspan fill="{theme["text"]}">{escape_xml(val)}</tspan>'
            f"</text>"
        )
        y += 22

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="310" viewBox="0 0 760 310">
  <style>
    text {{
      font-family: 'Fira Code', 'JetBrains Mono', Consolas, monospace;
      font-size: 13.5px;
    }}
  </style>
  <rect x="1" y="1" width="758" height="308" rx="10" fill="{theme['bg']}" stroke="{theme['border']}" stroke-width="1.5"/>
  <!-- Window Controls (macOS/Terminal style) -->
  <circle cx="24" cy="22" r="5.5" fill="#ff5f56"/>
  <circle cx="42" cy="22" r="5.5" fill="#ffbd2e"/>
  <circle cx="60" cy="22" r="5.5" fill="#27c93f"/>
  <text x="380" y="26" text-anchor="middle" fill="{theme['muted']}" font-size="12">bash — neofetch</text>
  <line x1="1" y1="38" x2="759" y2="38" stroke="{theme['border']}" stroke-width="1"/>
  {"".join(ascii_svg)}
  {"".join(info_svg)}
</svg>
"""


def main() -> None:
    os.makedirs("assets", exist_ok=True)
    stats = fetch_github_stats(USERNAME)

    for mode, theme in THEMES.items():
        svg_content = render_svg(stats, theme)
        output_path = f"assets/neofetch-{mode}.svg"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(svg_content)
        print(f"Generated {output_path}")


if __name__ == "__main__":
    main()