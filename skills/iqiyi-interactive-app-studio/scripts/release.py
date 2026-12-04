#!/usr/bin/env python3
"""Build a creator upload ZIP, three covers and a copy-ready listing."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import posixpath
import re
import sys
import tempfile
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageOps

FORM = json.loads((Path(__file__).resolve().parents[1] / "references/form.json").read_text("utf-8"))
NAME = re.compile(r"[A-Za-z0-9~_.\-\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af]+")
DEV_FILES = {"node_modules", "__MACOSX", "__pycache__", "package.json", "package-lock.json",
             "tsconfig.json", "jsconfig.json", "composer.json", "bower.json"}
CSS_URL = re.compile(r"""url\(\s*["']?([^)"']+?)["']?\s*\)|@import\s+["']([^"']+)["']""", re.I)


def listing_from(path):
    data = json.loads(path.read_text("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("发布资料应为 JSON 对象")
    for field in ("name", "description", "activity"):
        value = data.get(field, "")
        if not isinstance(value, str) or any(c in value for c in "\r\n"):
            raise ValueError(f"{field} 应为单行文本")
        data[field] = value.strip()
    if not data["name"]:
        raise ValueError("缺少应用名称")
    for field in ("name", "description"):
        length = len(data[field].encode("utf-16-le")) // 2
        if length > FORM[field + "_max"]:
            raise ValueError(f"{field} 超过表单长度上限，当前为 {length}")
    types = {v for group in FORM["categories"].values() for v in group}
    for field, options in (("categories", types), ("orientations", FORM["orientations"])):
        values = data.get(field)
        if not isinstance(values, list) or not values or any(
            not isinstance(v, str) or v not in options for v in values
        ):
            raise ValueError(f"{field} 需要填写表单内的有效选项")
        data[field] = list(dict.fromkeys(values))
    if not isinstance(data.get("primary_cover"), str) or data["primary_cover"] not in FORM["cover_sizes"]:
        raise ValueError("请选择主封面 portrait、square 或 landscape")
    return data


class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.base = ""
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "base" and "href" in attrs:
            self.base = attrs["href"] or ""
        if tag in {"img", "video", "audio", "script", "source", "iframe", "track", "embed", "input"}:
            self.urls.append(attrs.get("src"))
        if tag == "video":
            self.urls.append(attrs.get("poster"))
        if tag == "link" and set((attrs.get("rel") or "").lower().split()) & {
            "stylesheet", "icon", "preload", "modulepreload", "manifest"
        }:
            self.urls.append(attrs.get("href"))
        if tag == "style":
            self.in_style = True
        self.urls.extend(css_urls(attrs.get("style") or ""))

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.urls.extend(css_urls(data))


def css_urls(source):
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    return [match[0] or match[1] for match in CSS_URL.findall(source)]


def collect_files(build):
    files = {}
    for path in sorted(build.rglob("*")):
        relative = path.relative_to(build)
        if path.is_symlink() or any(
            part.startswith(".") or part in DEV_FILES or not NAME.fullmatch(part)
            for part in relative.parts
        ):
            raise ValueError(f"构建目录含不适合发布的路径：{relative}")
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix[1:].lower() not in FORM["extensions"]:
            raise ValueError(f"包内文件类型不受支持：{relative}")
        files[relative.as_posix()] = path
    if "index.html" not in files:
        raise ValueError("构建目录根部缺少 index.html")
    if not files["index.html"].read_bytes().strip():
        raise ValueError("入口文件为空")
    return files


def check_references(files):
    external = set()
    for name, path in files.items():
        ext = path.suffix.lower()
        if ext not in (".html", ".css"):
            continue
        source = path.read_text("utf-8-sig")
        base = ""
        if ext == ".html":
            parser = AssetParser()
            parser.feed(source)
            parser.close()
            urls, base = parser.urls, parser.base
        else:
            urls = css_urls(source)
        for url in filter(None, urls):
            url = url.strip()
            if not url or url.startswith("#"):
                continue
            resolved = urljoin(base, url) if base else url
            parsed = urlsplit(resolved)
            if parsed.scheme or parsed.netloc:
                if parsed.netloc:
                    external.add(parsed.netloc)
                continue
            if not parsed.path:
                continue
            value = unquote(parsed.path)
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), value))
            if value.startswith("/") or target not in files:
                raise ValueError(f"{name} 引用的资源无法在包内定位：{url}")
    return sorted(external)


def write_covers(args, folder):
    folder.mkdir()
    specs = {}
    for kind, size in FORM["cover_sizes"].items():
        source = getattr(args, "art_" + kind) or args.art
        with Image.open(source) as image:
            photo = ImageOps.exif_transpose(image).convert("RGBA")
        flat = Image.new("RGB", photo.size, "white")
        flat.paste(photo, mask=photo.getchannel("A"))
        frame = ImageOps.fit(flat, tuple(size), method=Image.Resampling.LANCZOS)
        path = folder / f"{kind}.jpg"
        for quality in (92, 85, 75, 65):
            frame.save(path, "JPEG", quality=quality, optimize=True)
            if path.stat().st_size <= FORM["cover_max_bytes"]:
                break
        else:
            raise ValueError(f"{kind} 封面超过 5M")
        with Image.open(path) as check:
            check.load()
            if check.format != "JPEG" or check.size != tuple(size):
                raise ValueError(f"{kind} 封面格式或尺寸错误")
        specs[kind] = f"{size[0]}×{size[1]}，{path.stat().st_size:,} 字节"
    return specs


def release(args):
    build = args.build.resolve()
    out = args.out.resolve()
    if out.exists() or out == build or build in out.parents:
        raise ValueError("请在构建目录之外选择尚未使用的发布目录")
    data = listing_from(args.listing)
    files = collect_files(build)
    external = check_references(files)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "release"
        stage.mkdir()
        archive = stage / "interactive-app.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as package:
            for name, path in files.items():
                package.write(path, name)
        packaged = archive.stat().st_size
        if packaged > FORM["zip_max_bytes"]:
            raise ValueError(f"ZIP 文件超过 20M（{packaged:,} 字节）")
        with ZipFile(archive) as package:
            if package.testzip() or set(package.namelist()) != set(files):
                raise ValueError("ZIP 文件回读失败")
            expanded = sum(info.file_size for info in package.infolist())
        specs = write_covers(args, stage / "covers")
        main = data["primary_cover"]
        lines = [
            "# 爱奇艺号发布资料", "",
            "| 表单字段 | 填写内容 |", "| --- | --- |",
            f"| 上传文件 | interactive-app.zip |",
            f"| 应用名称 | {escape_cell(data['name'])} |",
            f"| 应用简介 | {escape_cell(data['description']) or '（留空）'} |",
            f"| 小应用类型 | {'、'.join(data['categories'])} |",
            f"| 适合屏幕朝向 | {'、'.join(data['orientations'])} |",
            f"| 应用封面 | covers/{main}.jpg |",
            f"| 参与活动 | {escape_cell(data['activity']) or '不参加'} |", "",
            "## 交付文件", "",
            f"- ZIP 共 {len(files)} 个文件，压缩后 {packaged:,} 字节，展开后 {expanded:,} 字节。",
        ]
        lines.extend(f"- covers/{key}.jpg（{spec}）" for key, spec in specs.items())
        if expanded > FORM["zip_max_bytes"]:
            lines.append("- 展开后超过 20 MB，请精简资源或核对后台对总体积的判定。")
        if external:
            lines.append("- 静态资源涉及外部域名，请在 WebView 核对加载情况：" + "、".join(external))
        lines += ["", "[打开爱奇艺号发布页](https://creator.iqiyi.com/interactive-app/catalog/create)", ""]
        (stage / "发布资料.md").write_text("\n".join(lines), "utf-8")
        stage.rename(out)
    print(f"已生成 {out}，应用包 {packaged:,} 字节。")


def escape_cell(value):
    return value.replace("|", "\\|")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("build", "listing", "art", "out"):
        parser.add_argument("--" + key, type=Path, required=True)
    for kind in FORM["cover_sizes"]:
        parser.add_argument("--art-" + kind, type=Path)
    try:
        release(parser.parse_args())
    except (OSError, ValueError) as error:
        sys.exit(f"发布预检失败：{error}")


if __name__ == "__main__":
    main()
