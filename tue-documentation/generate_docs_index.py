#! /usr/bin/env python3
"""
Generate an overview page for the rosdoc2 documentation of a workspace.

Lists every package in the given package paths for which documentation exists in the docs directory.
"""

import argparse
import html
import re
import shutil
from pathlib import Path

from catkin_pkg.package import parse_package

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{project} documentation</title>
<style>
body {{ font-family: sans-serif; max-width: 60em; margin: 2em auto; padding: 0 1em; color: #222; }}
header {{ display: flex; align-items: center; gap: 1em; border-bottom: 1px solid #ccc; padding-bottom: 1em; }}
header img {{ height: 4em; }}
table {{ border-collapse: collapse; width: 100%; margin-top: 1em; }}
th, td {{ text-align: left; padding: 0.4em 0.6em; border-bottom: 1px solid #eee; vertical-align: top; }}
td.version {{ color: #666; white-space: nowrap; }}
footer {{ color: #666; font-size: 0.9em; margin-top: 2em; }}
</style>
</head>
<body>
<header>{logo}<h1>{project} documentation</h1></header>
<table>
<thead><tr><th>Package</th><th>Version</th><th>Description</th></tr></thead>
<tbody>
{rows}
</tbody>
</table>
<footer>&copy; {copyright}</footer>
</body>
</html>
"""

ROW = '<tr><td><a href="{name}/index.html">{name}</a></td><td class="version">{version}</td><td>{description}</td></tr>'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docs_dir", type=Path, help="rosdoc2 output directory, the index is written here")
    parser.add_argument("package_paths", type=Path, nargs="*", help="paths of all packages in the workspace")
    parser.add_argument("--project", default="tue-robotics")
    parser.add_argument("--copyright", default="Tech United Eindhoven")
    parser.add_argument("--logo", type=Path, help="image shown in the header, copied into docs_dir")
    args = parser.parse_args()

    packages = []
    for path in args.package_paths:
        package = parse_package(path)
        if (args.docs_dir / package.name / "index.html").is_file():
            packages.append(package)
    packages.sort(key=lambda p: p.name)

    rows = "\n".join(
        ROW.format(
            name=html.escape(p.name),
            version=html.escape(p.version),
            description=html.escape(re.sub(r"\s+", " ", p.description).strip()),
        )
        for p in packages
    )

    logo = ""
    if args.logo:
        shutil.copyfile(args.logo, args.docs_dir / args.logo.name)
        logo = f'<img src="{html.escape(args.logo.name)}" alt="">'

    index = args.docs_dir / "index.html"
    index.write_text(
        TEMPLATE.format(
            project=html.escape(args.project), copyright=html.escape(args.copyright), logo=logo, rows=rows
        )
    )
    print(f"Wrote overview of {len(packages)} packages to {index}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
