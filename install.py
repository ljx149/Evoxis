#!/usr/bin/env python3
"""Offline single-writer installer. The argument is the parent of the skill."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

NAME = "evoxis"
SOURCE = Path(__file__).resolve().parent / "skills" / NAME
RECEIPT = ".evoxis-receipt.json"


def require(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def inventory(root):
    require(root.is_dir() and not root.is_symlink(), "需要正常的目录")
    result = {}
    for f in sorted(root.rglob("*")):
        require(not f.is_symlink() and (f.is_file() or f.is_dir()), "目录包含链接或特殊文件，已停止")
        key = f.relative_to(root).as_posix()
        if key != RECEIPT:
            result[key] = hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else "dir"
    return result


def validate(root):
    files = inventory(root)
    for key in ("VERSION", "SKILL.md", "scripts/evoxis.py", "agents/openai.yaml",
                "assets/records.md", "references/tools.md", "references/governance.md",
                "references/quality.md","references/memory.md","references/work.md"):
        require(key in files and (root/key).is_file(), "缺少 "+key)
    require("name: "+NAME in (root/"SKILL.md").read_text(encoding="utf-8").splitlines()[:4],
            "名称不一致")
    return files


def backup(old, files, data):
    folder = data/"backups"
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(prefix="evoxis-",suffix=".zip",dir=folder,delete=False) as f:
        with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED) as z:
            for name in [*files,RECEIPT]:
                z.write(old/name,name)
        f.flush()
        os.fsync(f.fileno())
    with zipfile.ZipFile(f.name) as z:
        require(z.testzip() is None, "备份校验失败")
        for k,v in files.items():
            if v!="dir":
                require(hashlib.sha256(z.read(k)).hexdigest()==v,"备份内容不一致")
    print("旧版备份",f.name)


def install(parent, update=False):
    parent=parent.expanduser().resolve()
    target=parent/NAME
    data=Path(os.environ.get("EVOXIS_HOME") or Path.home()/".evoxis").expanduser().resolve()
    require(not target.is_symlink(),"目标是链接，拒绝覆盖")
    require(target!=SOURCE and SOURCE not in target.parents and target not in SOURCE.parents,
            "安装目标与源码重叠")
    require(data!=target and target not in data.parents,"请将 EVOXIS_HOME 设到安装目录外")
    source=validate(SOURCE)
    require(not (SOURCE/RECEIPT).exists(),"请使用发行源码目录")
    old=None
    if target.exists():
        old=inventory(target)
        receipt=target/RECEIPT
        require(receipt.is_file(),"已有非托管安装，请先手动迁移或选择其他目录")
        require(json.loads(receipt.read_text(encoding="utf-8"))==old,
                "检测到本地核心改动。保留原文件，请先手工比对迁移")
        if old==source:
            print("已安装相同内容",target)
            return
        require(update,"已有旧版，确认来源后使用 --update")
    parent.mkdir(parents=True, exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".evoxis-",dir=parent))
    previous=stage/"previous"
    try:
        new=stage/"new"
        shutil.copytree(SOURCE,new,symlinks=True)
        require(validate(new)==source,"复制校验失败")
        (new/RECEIPT).write_text(json.dumps(source,sort_keys=True),encoding="utf-8")
        if old is not None:
            backup(target,old,data)
            require(inventory(target)==old,"更新过程中有其他写入")
            target.rename(previous)
        try:
            require(not target.exists() and not target.is_symlink(),"出现并发安装")
            new.rename(target)
        except BaseException:
            if previous.exists() and not target.exists() and not target.is_symlink():
                previous.rename(target)
            raise
        if previous.exists():
            shutil.rmtree(previous)
        print("安装完成",target)
    finally:
        if previous.exists():
            print("保留现场供手工恢复",stage,file=sys.stderr)
        else:
            shutil.rmtree(stage,ignore_errors=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent",type=Path,help="Skill 的父目录")
    parser.add_argument("--update",action="store_true",help="确认替换内容不同的托管版本")
    args=parser.parse_args()
    try:
        install(args.parent,args.update)
    except (OSError,ValueError,zipfile.BadZipFile) as exc:
        sys.exit(str(exc))
