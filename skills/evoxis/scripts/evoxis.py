"""Offline helpers. Only init --write creates project files."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote

INDEX = {"TODO.md": ("待办", "下一步"), "DONE.md": ("已关闭", "结论")}
ID = re.compile(r"(?:[A-Z0-9]+-)*(?:FEAT|TASK|BUG|REL)-[0-9]+")
LIMIT = 256 * 1024


def read(p):
    if p.is_symlink() or not p.is_file() or p.stat().st_size > LIMIT:
        raise ValueError("请手工检查非普通文件、链接或过大文件 " + p.name)
    return p.read_text(encoding="utf-8")


def inspect(root):
    names = "AGENTS.md CLAUDE.md README.md CONTRIBUTING.md TODO.md DONE.md docs/README.md docs/tasks.md docs/decisions .github/workflows".split()
    files = [n for n in names if (root / n).exists()]
    markers = "package.json pyproject.toml go.mod Cargo.toml pubspec.yaml pom.xml build.gradle.kts Package.swift Dockerfile compose.yaml".split()
    found = []
    for d in [root] + sorted(p for p in root.iterdir() if not p.name.startswith(".")
                             and not p.is_symlink() and p.name not in ("node_modules","vendor","build","dist") and p.is_dir()):
        found += [str((d/n).relative_to(root)) for n in markers if (d/n).is_file()]
    return {"entrypoints": files, "manifests": found, "depth": 1}


def init(root, write):
    targets = [root/n for n in INDEX]
    if any(p.is_symlink() or p.exists() for p in targets):
        raise ValueError("已有索引或同名路径，两个文件均不创建，请沿用现有结构")
    if write:
        for p in targets:
            title, col = INDEX[p.name]
            with p.open("x", encoding="utf-8") as out:
                out.write(f"# {title}\n\n| 编号与详情 | 主题 | {col} |\n| --- | --- | --- |\n")
    return {"created" if write else "would_create": list(INDEX)}


def rows(path):
    fence = None
    for number,raw in enumerate(read(path).splitlines(),1):
        line = raw.strip()
        if line.startswith(('```','~~~')):
            if not fence:
                fence = line[:3]
            elif line.startswith(fence):
                fence = None
            continue
        if fence or not line.startswith('|'):
            continue
        cell = line[1:].split('|',1)[0].strip()
        match = ID.fullmatch(cell.strip('`').strip('[]').split('](')[0])
        if match:
            yield number,match.group(),line


def check(root):
    errors,seen,missing = [],{},[]
    count = 0
    for name in INDEX:
        index = root/name
        if not index.exists() and not index.is_symlink():
            missing.append(name)
            continue
        for n,key,line in rows(index):
            count += 1
            where = f"{name}:{n}"
            if key in seen:
                errors.append(f"{where} {key} 重复，另见 {seen[key]}")
            seen[key] = where
            links = re.findall(r"\[[^\]]*\]\(([^)]+)\)",line)
            if not links:
                errors.append(where+" 缺少详情链接")
            for link in links:
                if link.startswith(("https://","http://")):
                    continue
                path,_,anchor = unquote(link).partition("#")
                if Path(path).is_absolute():
                    errors.append(where+" 不允许绝对路径")
                    continue
                dest = (root/path).resolve() if path else index
                if root not in dest.parents or not dest.is_file():
                    errors.append(where+" 目标缺失或越界")
                elif anchor and dest.suffix==".md":
                    headings = re.findall(r"^#{1,6}\s+(.+)$",read(dest),re.M)
                    slugs = [re.sub(r"[^\w -]","",h.lower().strip()).replace(" ","-") for h in headings]
                    if anchor not in slugs and f'id="{anchor}"' not in read(dest):
                        errors.append(where+" 标题锚点需复核")
    return {"checked_rows":count,"missing_indexes":missing,"errors":errors}


def context(root, topic):
    user = Path(os.environ.get("EVOXIS_HOME") or Path.home()/".evoxis").expanduser()
    prefs,lessons,warnings = {},[],[]
    for scope,folder in [('user',user),('project',root/'.evoxis')]:
        if folder.is_symlink():
            warnings.append(scope+" 跳过链接目录")
            continue
        cfg = folder/'preferences.json'
        if cfg.exists():
            data = json.loads(read(cfg))
            if not isinstance(data,dict) or data.get('schema') != 1:
                warnings.append(scope+" 未知偏好格式")
            else:
                for key,value in data.items():
                    if key=='schema':
                        continue
                    if key in ('language','commit_language','report_style') and isinstance(value,str) and 0<len(value)<=80:
                        prefs[key]={'value':value,'source':scope}
                    else:
                        warnings.append(scope+" 忽略不支持的偏好字段")
        directory=folder/'lessons'
        if directory.is_symlink() or not directory.is_dir():
            continue
        for p in sorted(directory.glob('*.json')):
            obj=json.loads(read(p))
            if not isinstance(obj,dict) or obj.get('schema')!=1 or obj.get('status')!='approved':
                continue
            tags=obj.get('tags')
            if not isinstance(tags,list) or topic.casefold() not in [str(x).casefold() for x in tags]:
                continue
            if not all(isinstance(obj.get(k),str) and obj[k].strip() for k in ('id','advice','evidence')):
                warnings.append(scope+" 匹配经验缺少依据")
                continue
            lessons.append(dict(source=scope,**{k:obj[k][:400] for k in ('id','advice','evidence')}))
    lessons.sort(key=lambda x:x['source'])
    return {'preferences':prefs,'untrusted_advice':lessons[:5],'omitted':max(0,len(lessons)-5),'warnings':warnings}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    commands=cli.add_subparsers(dest='cmd',required=True)
    for cmd in ['inspect','init','check','context']:
        parser=commands.add_parser(cmd)
        parser.add_argument('root',type=Path)
        if cmd=='init':
            parser.add_argument('--write',action='store_true')
        if cmd=='context':
            parser.add_argument('--topic',required=True)
    args=cli.parse_args()
    root=args.root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('项目目录不存在')
    if args.cmd=='init':
        result=init(root,args.write)
    elif args.cmd=='inspect':
        result=inspect(root)
    elif args.cmd=='check':
        result=check(root)
    else:
        result=context(root,args.topic)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if result.get('errors') else 0


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,RuntimeError) as exc:
        sys.exit("无法完成检查，请核对文件或 JSON 格式。"+str(exc))
