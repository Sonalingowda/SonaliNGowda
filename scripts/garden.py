"""Render the public contribution calendar using GitHub's own intensity levels."""
from datetime import date
import json
from pathlib import Path
import subprocess

query = """{user(login:"Sonalingowda"){contributionsCollection{
 contributionCalendar{totalContributions weeks{contributionDays{
 date weekday contributionLevel
 }}}}}}"""
raw = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
calendar = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
assert 52 <= len(weeks) <= 54
colors = dict(zip(["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE",
                   "FOURTH_QUARTILE"], ["#25213d","#49327d","#8054cc","#b48aff","#e6d5ff"]))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 864 202">',
       '<rect width="864" height="202" rx="16" fill="#100e20"/>',
       '<g fill="#c7b9ed" font-family="monospace" font-size="13">',
       f'<text x="28" y="30" font-size="17">{calendar["totalContributions"]:,} contributions in the last year</text>',
       '<text x="664" y="30">Less</text><text x="800" y="30">More</text>']
for i, color in enumerate(colors.values()):
    svg.append(f'<rect x="{709+i*16}" y="19" width="12" height="12" rx="3" fill="{color}"/>')
for i, week in enumerate(weeks):
    x = 28 + 15*i
    for day in week["contributionDays"]:
        dt = date.fromisoformat(day["date"])
        if dt.day == 1 and i < 52:
            svg.append(f'<text x="{x}" y="62">{dt:%b}</text>')
        y = 75 + 15*day["weekday"]
        color = colors[day["contributionLevel"]]
        svg.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"/>')
svg.append('</g></svg>')
Path("assets/garden.svg").write_text("\n".join(svg))
readme = Path("README.md")
link = "[Explore my contributions on GitHub ↗]"
readme.write_text(readme.read_text().replace(link, "[![My GitHub contribution calendar](assets/garden.svg)]"))
