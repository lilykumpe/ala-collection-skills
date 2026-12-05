#!/usr/bin/env python3
"""Build the skills from one source of each shared file.

    python3 build.py              # build skills/ for the QM profile
    python3 build.py --zip        # also write one ZIP per skill, and one with all four, to dist/
    python3 build.py --profile profiles/<other>

Everything under skills/ is generated: edit src/ and profiles/, then build.
Checks the Agent Skills rules (name, description length, compatibility length, SKILL.md under 500 lines),
with claude.ai's shorter limit of 200 characters for the description.
"""
import argparse, json, os, re, shutil, sys, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "skills")
SHARED = {"scripts": ["ala.py"], "references": ["caveats.md", "recipes.md"]}
MAP_SKILLS = {"ala-records-map"}


def version():
    m = re.search(r'^VERSION = "([^"]+)"', open(os.path.join(SRC, "ala.py"), encoding="utf-8").read(), re.M)
    return m.group(1)


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if re.match(r"^[a-z-]+:", line):
            k, _, v = line.partition(":")
            out[k] = v.strip()
    return out


def check(name, text):
    problems = []
    fm = frontmatter(text)
    if fm.get("name") != name:
        problems.append("name in frontmatter must match the folder")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        problems.append("name must be lowercase letters, digits and single hyphens, at most 64 characters")
    # The Agent Skills standard allows 1,024 characters; claude.ai allows 200 (checked 5 December 2026).
    if not 1 <= len(fm.get("description", "")) <= 200:
        problems.append("description must be 1 to 200 characters for claude.ai (is %d)" % len(fm.get("description", "")))
    if len(fm.get("compatibility", "")) > 500:
        problems.append("compatibility must be at most 500 characters")
    if text.count("\n") >= 500:
        problems.append("SKILL.md should stay under 500 lines")
    if "{{" in text:
        problems.append("unfilled placeholder: " + re.search(r"\{\{\w+\}\}", text).group(0))
    return problems


def add(z, path, arcname):
    """Add a file readable by everyone (0644) with a fixed date, so ZIPs are the same on every machine.
    ChatGPT has been reported to refuse skills from ZIPs whose files are 0600."""
    info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
    info.external_attr = 0o100644 << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    with open(path, "rb") as f:
        z.writestr(info, f.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", default=os.path.join(ROOT, "profiles", "qm"))
    ap.add_argument("--zip", action="store_true")
    a = ap.parse_args()
    prof_dir = os.path.abspath(a.profile)
    prof = json.load(open(os.path.join(prof_dir, "profile.json"), encoding="utf-8"))
    reg = prof.get("regions") or {}
    fill = {"MUSEUM": prof["institution"]["name"], "SHORT": prof["institution"]["short_name"],
            "EXAMPLES": ", ".join(prof.get("registration_numbers", {}).get("examples", [])[:4]),
            "REGION_LABEL": reg.get("label", "museum collecting region"),
            "VERSION": version(), "PROFILE_VERSION": prof.get("profile_version", ""),
            "ANSWER_RULES": open(os.path.join(SRC, "answer_rules.md"), encoding="utf-8").read().strip()}
    os.makedirs(OUT, exist_ok=True)
    built, failed = [], False
    for name in sorted(os.listdir(os.path.join(SRC, "skills"))):
        src_md = os.path.join(SRC, "skills", name, "SKILL.md")
        if not os.path.exists(src_md):
            continue
        text = open(src_md, encoding="utf-8").read()
        for k, v in fill.items():
            text = text.replace("{{%s}}" % k, v)
        problems = check(name, text)
        if problems:
            failed = True
            print("%s: %s" % (name, "; ".join(problems)), file=sys.stderr)
            continue
        dest = os.path.join(OUT, name)
        if os.path.exists(dest):
            shutil.rmtree(dest)
        for sub, files in SHARED.items():
            os.makedirs(os.path.join(dest, sub))
            for f in files:
                shutil.copy2(os.path.join(SRC, f), os.path.join(dest, sub, f))
        os.makedirs(os.path.join(dest, "assets"))
        shutil.copy2(os.path.join(prof_dir, "profile.json"), os.path.join(dest, "assets", "profile.json"))
        if reg.get("file"):
            shutil.copy2(os.path.join(prof_dir, reg["file"]), os.path.join(dest, "assets", reg["file"]))
        if name in MAP_SKILLS:
            shutil.copy2(os.path.join(SRC, "map_template.html"), os.path.join(dest, "assets", "map_template.html"))
        with open(os.path.join(dest, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(text)
        built.append(name)
    if failed:
        sys.exit(1)
    if a.zip:
        dist = os.path.join(ROOT, "dist")
        os.makedirs(dist, exist_ok=True)
        allzip = zipfile.ZipFile(os.path.join(dist, "ala-collection-skills-%s.zip" % fill["VERSION"]), "w", zipfile.ZIP_DEFLATED)
        for name in built:
            with zipfile.ZipFile(os.path.join(dist, "%s-%s.zip" % (name, fill["VERSION"])), "w", zipfile.ZIP_DEFLATED) as z:
                for base, dirs, files in os.walk(os.path.join(OUT, name)):
                    dirs.sort()
                    for f in sorted(files):
                        if f == ".DS_Store" or "__pycache__" in base:
                            continue
                        p = os.path.join(base, f)
                        add(z, p, os.path.relpath(p, OUT))
                        add(allzip, p, os.path.relpath(p, OUT))
        allzip.close()
    print("Built %d skills for %s (version %s): %s" % (len(built), fill["MUSEUM"], fill["VERSION"], ", ".join(built)))


if __name__ == "__main__":
    main()
