"""Tests for scripts/library.py. They work on temporary folders only."""

import argparse
import contextlib
import datetime
import http.server
import io
import json
import re
import shutil
import sys
import tempfile
import threading
import unittest
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
REPOSITORY = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY / "scripts"))

import library  # noqa: E402

TOPICS = [
    "ai-models", "ai-agents", "skills", "plugins-mcp", "context-memory", "prompt-engineering",
    "development", "automation", "voice-audio", "knowledge-management", "research",
    "tools-websites", "people-channels",
]
TYPES = [
    "article", "paper", "documentation", "repository", "skill", "plugin", "tool", "model",
    "website", "video", "course", "review", "person", "channel",
]

ROOT_PAGES = {
    "README.md": "# Test\n\n[한국어](README.ko.md)\n\nA test library.\n",
    "README.ko.md": "# 시험\n\n[English](README.md)\n\n시험용 라이브러리입니다.\n",
    "CONTRIBUTING.md": "# Contributing\n\n[한국어](CONTRIBUTING.ko.md)\n\n"
                       "## Add a resource\n\nRun new.\n\n## Make a collection\n\nRun new-collection.\n",
    "CONTRIBUTING.ko.md": "# 기여 안내\n\n[English](CONTRIBUTING.md)\n\n"
                          "## 자료 추가하기\n\nnew를 실행합니다.\n\n## 묶음 만들기\n\nnew-collection을 실행합니다.\n",
}


def run(root, *arguments):
    """Run a command and return its exit code, output and error output."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = library.main(["--root", str(root)] + list(arguments))
        except SystemExit as error:
            code = error.code
    for text in (out.getvalue(), err.getvalue()):
        text.encode("utf-8")  # A real terminal cannot print a lone surrogate.
    return code, out.getvalue(), err.getvalue()


def snapshot(root):
    return {
        path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in Path(root).rglob("*") if path.is_file()
    }


class TemporaryLibrary(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "library"
        self.root.mkdir()
        self.fill(self.root)

    def fill(self, root):
        for name, text in ROOT_PAGES.items():
            (root / name).write_text(text, encoding="utf-8")
        (root / "catalog").mkdir()
        shutil.copy(REPOSITORY / "catalog/taxonomy.json", root / "catalog/taxonomy.json")
        shutil.copytree(REPOSITORY / "templates", root / "templates")

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self, name):
        return (self.root / name).read_text(encoding="utf-8")

    def replace(self, name, old, new):
        text = self.read(name)
        self.assertIn(old, text)
        self.write(name, text.replace(old, new, 1))

    def add(self, topic="ai-agents", name="first-note", root=None, **changes):
        meta = {
            "id": name, "topic": topic, "type": "article",
            "title": {"en": "Notes on " + name, "ko": name + " 메모"},
            "url": "https://site.test/" + name,
            "authors": ["Test Author"], "tags": ["long-context"],
            "summary": {"en": "It explains memory.", "ko": "기억을 설명합니다."},
            "status": "read", "last_checked": "2026-01-02", "added": "2026-01-01",
        }
        meta.update(changes)
        folder = (root or self.root) / "resources" / topic / name
        folder.mkdir(parents=True)
        (folder / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        for lang, other, sentence in (("en", "ko", "This is a test note."), ("ko", "en", "시험용 메모입니다.")):
            sections = "".join(
                "\n## {}\n\n{}\n".format(title, sentence) for title in library.RESOURCE_HEADINGS[lang])
            (folder / library.PAGES[lang]).write_text("# {}\n\n[{}]({})\n{}".format(
                re.sub(r"([\[\]|*])", r"\\\1", meta["title"][lang]), other, library.PAGES[other], sections),
                encoding="utf-8")
        return "resources/{}/{}/".format(topic, name)

    def add_collection(self, name="starter", resources=("first-note",), topic="ai-agents"):
        folder = "collections/{}/".format(name)
        self.write(folder + "meta.json", json.dumps({
            "id": name, "title": {"en": "Starter", "ko": "시작 묶음"},
            "summary": {"en": "It helps a beginner.", "ko": "처음 시작할 때 봅니다."},
            "resources": list(resources), "added": "2026-01-01"}, ensure_ascii=False))
        for lang, title, other, sentence in (
                ("en", "Starter", "ko", "Read this."), ("ko", "시작 묶음", "en", "이 자료를 읽습니다.")):
            links = " ".join("[note](../../resources/{}/{}/{})".format(
                topic, item, library.PAGES[lang]) for item in resources)
            self.write(folder + library.PAGES[lang], "# {}\n\n[{}]({})\n\n## {}\n\n{}\n\n## {}\n\n{} {}\n".format(
                title, other, library.PAGES[other], library.COLLECTION_HEADINGS[lang][0], sentence,
                library.COLLECTION_HEADINGS[lang][1], sentence, links))
        return folder

    def change_meta(self, folder, **changes):
        meta = json.loads(self.read(folder + "meta.json"))
        meta.update(changes)
        self.write(folder + "meta.json", json.dumps(
            {key: value for key, value in meta.items() if value is not None}, ensure_ascii=False))

    def build(self):
        code, out, err = run(self.root, "build")
        self.assertEqual(code, 0, out + err)
        return out

    def assert_passes(self):
        code, out, err = run(self.root, "check")
        self.assertEqual(code, 0, out + err)

    def assert_reports(self, *expected):
        """The check must fail with a line that holds the path and the message."""
        code, out, _ = run(self.root, "check")
        self.assertEqual(code, 1, out)
        for path, message in expected:
            self.assertTrue(
                any(line.startswith(path) and message in line for line in out.splitlines()),
                "{!r} with {!r} is not in:\n{}".format(path, message, out))
        return out


class BuildTest(TemporaryLibrary):
    def test_empty_library(self):
        self.build()
        self.assert_passes()
        index = json.loads(self.read("catalog/index.json"))
        self.assertEqual([topic["id"] for topic in index["topics"]], TOPICS)
        self.assertEqual((index["resources"], index["collections"]), ([], []))
        for topic in TOPICS:
            self.assertIn("no resources yet", self.read("resources/{}/README.md".format(topic)))
            self.assertIn("CONTRIBUTING.ko.md#", self.read("resources/{}/README.ko.md".format(topic)))
        self.assertIn("There are 0 resources.", self.read("resources/README.md"))

    def test_library_with_resources(self):
        folder = self.add(type="paper", status="tried")
        self.add(topic="ai-models", name="z-note")
        self.add_collection()
        self.build()
        self.assert_passes()
        index = json.loads(self.read("catalog/index.json"))
        self.assertEqual([item["id"] for item in index["resources"]], ["z-note", "first-note"])
        entry = index["resources"][1]
        self.assertEqual(entry["pages"], {"en": folder + "README.md", "ko": folder + "README.ko.md"})
        for path in entry["pages"].values():
            self.assertTrue((self.root / path).is_file())
        self.assertEqual(index["collections"][0]["resources"], ["first-note"])
        self.assertEqual([topic["count"] for topic in index["topics"]][:3], [1, 1, 0])
        listing = self.read("resources/ai-agents/README.md")
        for text in ("Notes on first-note", "first-note/README.md", "https://site.test/first-note", "Paper",
                     "It explains memory.", "`long-context`", "Tried", "2026-01-02", "There is 1 resource."):
            self.assertIn(text, listing)
        listing = self.read("resources/ai-agents/README.ko.md")
        for text in ("first-note 메모", "first-note/README.ko.md", "논문", "기억을 설명합니다.", "써 봄", "2026-01-02"):
            self.assertIn(text, listing)
        self.assertIn("../resources/ai-agents/first-note/README.ko.md", self.read("collections/README.ko.md"))

    def test_same_input_gives_same_bytes(self):
        entries = [("skills", "b-note"), ("ai-agents", "c-note"), ("skills", "a-note")]
        other = self.root.parent / "elsewhere"
        other.mkdir()
        self.fill(other)
        for topic, name in entries:
            self.add(topic, name)
        for topic, name in reversed(entries):
            self.add(topic, name, root=other)
        self.build()
        self.assertEqual(run(other, "build")[0], 0)
        first, second = snapshot(self.root), snapshot(other)
        self.assertEqual({name: item[0] for name, item in first.items()},
                         {name: item[0] for name, item in second.items()})
        self.assertIn("0 files changed", self.build())
        self.assertEqual(snapshot(self.root), first)

    def test_table_survives_special_characters(self):
        title = "A | B [c] *d* \\ <e> `f` $g$ & h"
        self.add(title={"en": title, "ko": "가 | 나"}, url="https://site.test/a_(b)|c",
                 summary={"en": "Pipes | and ](x) here", "ko": "세로줄 | 과 ](x) 기호"})
        self.write("resources/ai-agents/first-note/README.md", self.read(
            "resources/ai-agents/first-note/README.md").replace(
                self.read("resources/ai-agents/first-note/README.md").splitlines()[0],
                "# " + re.sub(r"([\\|\[\]*<>`$])", r"\\\1", title)))
        self.build()
        self.assert_passes()
        for name in ("README.md", "README.ko.md"):
            row = [line for line in self.read("resources/ai-agents/" + name).splitlines() if "first-note" in line][0]
            self.assertEqual(len(re.findall(r"(?<!\\)\|", row.replace("\\\\", ""))), 7, row)
            self.assertIn("https://site.test/a_%28b%29%7Cc", row)

    def test_build_writes_nothing_when_the_catalog_is_wrong(self):
        self.build()
        self.add(type="unknown")
        before = snapshot(self.root)
        code, _, err = run(self.root, "build")
        self.assertEqual(code, 1)
        self.assertIn("type must be one of", err)
        self.assertEqual(snapshot(self.root), before)


class NewTest(TemporaryLibrary):
    def test_new_files_pass_once_filled_in(self):
        self.build()
        self.assertEqual(run(self.root, "new", "ai-agents", "first-note")[0], 0)
        folder = "resources/ai-agents/first-note/"
        self.assert_reports(
            (folder + "meta.json", "placeholders"), (folder + "README.md", "placeholders"),
            (folder + "README.ko.md", "placeholders"))
        meta = json.loads(self.read(folder + "meta.json"))
        self.assertEqual((meta["id"], meta["topic"]), ("first-note", "ai-agents"))
        self.assertEqual(meta["added"], datetime.date.today().isoformat())
        self.change_meta(
            folder, type="article", title={"en": "Title", "ko": "제목"}, url="https://site.test/", authors=[],
            tags=["memory"], summary={"en": "It is short.", "ko": "짧습니다."})
        for page, title, text in (("README.md", "Title", "Some text."), ("README.ko.md", "제목", "설명입니다.")):
            body = re.sub(r"^# .*", "# " + title, self.read(folder + page))
            self.write(folder + page, re.sub(r"\{\{FILL.*?\}\}", text, body))

        self.assertEqual(run(self.root, "new-collection", "starter")[0], 0)
        folder = "collections/starter/"
        self.assert_reports((folder + "meta.json", "placeholders"), (folder + "README.ko.md", "placeholders"))
        self.change_meta(folder, title={"en": "Title", "ko": "제목"}, resources=["first-note"],
                         summary={"en": "It is short.", "ko": "짧습니다."})
        for page, title, text in (("README.md", "Title", "Text"), ("README.ko.md", "제목", "설명")):
            body = re.sub(r"^# .*", "# " + title, self.read(folder + page))
            link = "{} [x](../../resources/ai-agents/first-note/{})".format(text, page)
            self.write(folder + page, re.sub(r"\{\{FILL.*?\}\}", link, body))
        self.build()
        self.assert_passes()

    def test_new_refuses_to_overwrite(self):
        self.add()
        self.add_collection()
        (self.root / "resources/skills/empty-folder").mkdir(parents=True)
        before = snapshot(self.root)
        for arguments in (
                ("new", "ai-agents", "first-note"), ("new", "skills", "first-note"), ("new", "skills", "starter"),
                ("new", "skills", "empty-folder"), ("new-collection", "starter"), ("new-collection", "first-note")):
            code, _, err = run(self.root, *arguments)
            self.assertEqual(code, 1, arguments)
            self.assertIn("already", err)
        self.assertEqual(snapshot(self.root), before)

    def test_new_refuses_bad_names(self):
        before = snapshot(self.root)
        for arguments in (("new", "no-topic", "note"), ("new", "skills", "Bad_Name"), ("new", "skills", "../x"),
                          ("new-collection", "a/b")):
            self.assertEqual(run(self.root, *arguments)[0], 1, arguments)
        self.assertEqual(snapshot(self.root), before)


class CheckTest(TemporaryLibrary):
    """Each check must catch at least one real mistake."""

    def setUp(self):
        super().setUp()
        self.folder = self.add()
        self.meta = self.folder + "meta.json"
        self.build()
        self.assert_passes()

    def test_check_changes_nothing(self):
        before = snapshot(self.root)
        self.assert_passes()
        self.assertEqual(snapshot(self.root), before)
        self.write("resources/README.md", "stale\n")
        self.change_meta(self.folder, type="nothing")
        before = snapshot(self.root)
        self.assertEqual(run(self.root, "check")[0], 1)
        self.assertEqual(snapshot(self.root), before)

    def test_all_problems_are_reported_together(self):
        self.change_meta(self.folder, type="nothing", added="2026-02-30")
        self.replace("README.md", "A test", "[gone](gone.md) A test")
        out = self.assert_reports(
            (self.meta, "type must be"), (self.meta, "added must be"), ("README.md:5", "gone.md"))
        self.assertIn("3 problems found.", out)

    def test_missing_and_unknown_fields(self):
        for field in library.RESOURCE_FIELDS:
            with self.subTest(field=field):
                original = self.read(self.meta)
                self.change_meta(self.folder, **{field: None})
                self.assert_reports((self.meta, "missing field " + field))
                self.write(self.meta, original)
        self.change_meta(self.folder, rating=5, title={"en": "Notes", "fr": "Notes"})
        self.assert_reports((self.meta, "unknown field rating"), (self.meta, "unknown field title.fr"),
                            (self.meta, "missing field title.ko"))

    def test_field_formats(self):
        for changes, message in (
                ({"id": "other"}, "id must be the same"),
                ({"topic": "skills"}, "topic must be the same"),
                ({"type": ["article"]}, "type must be one of"),
                ({"status": "liked"}, "status must be one of"),
                ({"title": "Text"}, "title must have en and ko"),
                ({"title": {"en": "", "ko": "제목"}}, "title.en must be text"),
                ({"summary": {"en": "Two\nlines", "ko": "요약"}}, "one line"),
                ({"summary": {"en": "Fine", "ko": "Not Korean"}}, "summary.ko is not written in Korean"),
                ({"summary": {"en": "영어가 아닌 요약", "ko": "요약"}}, "summary.en is not written in English"),
                ({"authors": "Someone"}, "authors must be a list"),
                ({"authors": [""]}, "each author must be text"),
                ({"tags": []}, "tags must have at least one item"),
                ({"tags": ["Long Context"]}, "kebab-case"),
                ({"tags": ["a", "a"]}, "repeated item"),
                ({"tags": ["article"]}, "is a type"),
                ({"url": "ftp://site.test/a"}, "http or https"),
                ({"url": "https://"}, "http or https"),
                ({"url": "https://site.test/a b"}, "http or https"),
                ({"url": "https://name:word" + "@site.test/"}, "user name or password"),
                ({"last_checked": "2026-02-30"}, "real date"),
                ({"last_checked": "20260101"}, "real date"),
                ({"added": 20260101}, "real date")):
            with self.subTest(changes=changes):
                original = self.read(self.meta)
                self.change_meta(self.folder, **changes)
                self.assert_reports((self.meta, message))
                self.write(self.meta, original)

    def test_future_dates_have_one_day_of_slack(self):
        today = datetime.datetime.now(datetime.timezone.utc).date()
        self.change_meta(self.folder, added=(today + datetime.timedelta(days=1)).isoformat())
        self.build()
        self.assert_passes()
        self.change_meta(self.folder, added=(today + datetime.timedelta(days=3)).isoformat())
        self.assert_reports((self.meta, "added is in the future"))

    def test_broken_json(self):
        self.write(self.meta, "{")
        self.assert_reports((self.meta, "invalid JSON"))
        self.write(self.meta, '{"id": "a", "id": "b"}')
        self.assert_reports((self.meta, "more than once"))
        self.write(self.meta, "[]")
        self.assert_reports((self.meta, "must be a JSON object"))

    def test_taxonomy_mistakes(self):
        taxonomy = json.loads(self.read("catalog/taxonomy.json"))
        taxonomy["types"].append(dict(taxonomy["types"][0], extra=1))
        self.write("catalog/taxonomy.json", json.dumps(taxonomy))
        self.assert_reports(("catalog/taxonomy.json", "is repeated"), ("catalog/taxonomy.json", "unknown field"))
        (self.root / "catalog/taxonomy.json").unlink()
        self.assert_reports(("catalog/taxonomy.json", "file is missing"))

    def test_repeated_id(self):
        self.add(topic="skills", url="https://site.test/other")
        self.assert_reports(("resources/skills/first-note/meta.json", "already used"))

    def test_repeated_id_between_resource_and_collection(self):
        self.add_collection("first-note")
        self.assert_reports(("collections/first-note/meta.json", "already used"))

    def test_repeated_url(self):
        self.change_meta(self.folder, url="https://site.test/page?a=1")
        self.add(name="second-note", url="https://SITE.test:443/page/?utm_source=x&a=1&fbclid=y#part")
        self.assert_reports(("resources/ai-agents/second-note/meta.json", "url is already listed"))
        self.change_meta("resources/ai-agents/second-note/", url="https://site.test/page?a=2")
        self.build()
        self.assert_passes()

    def test_url_encoding(self):
        same = (
            ("/a%7Eb", "/a~b"), ("/%61", "/a"), ("/a%2fb", "/a%2Fb"), ("/%ED%95%9C", "/\ud55c"),
            ("/a?q=%61", "/a?q=a"), ("/a?q=%3d", "/a?q=%3D"), ("/a?b=1&a=2", "/a?a=2&b=1"),
            ("/a?%75tm_source=x", "/a"))
        different = (
            ("/a%2Fb", "/a/b"), ("/a%3Fb", "/a?b"), ("/a%23b", "/a"), ("/a%2F", "/a"), ("/a%252Fb", "/a%2Fb"),
            ("/%FF", "/%FE"), ("/a?q=1%262", "/a?q=1&2"), ("/a?q=1%26b=2", "/a?q=1&b=2"), ("/a?q=%FF", "/a?q=%FE"),
            ("/a?q=a%2Bb", "/a?q=a+b"), ("/a?q=b%3Dc", "/a?q=b=c"), ("/a?q=1&q=2", "/a?q=2&q=1"))
        self.add(name="second-note")
        for pairs, repeated in ((same, True), (different, False)):
            for first, second in pairs:
                with self.subTest(first=first, second=second):
                    self.change_meta(self.folder, url="https://site.test" + first)
                    self.change_meta("resources/ai-agents/second-note/", url="https://site.test" + second)
                    self.assertEqual("url is already listed" in run(self.root, "check")[1], repeated)

    def test_addresses_of_the_same_page(self):
        """CONTRIBUTING.md and CONTRIBUTING.ko.md describe these rules."""
        self.add(name="second-note")
        self.change_meta(self.folder, url="https://site.test/page")
        for url, repeated in (
                ("http://site.test/page", True), ("https://SITE.test/page", True), ("https://site.test/page/", True),
                ("https://site.test/page#part", True), ("https://site.test/page?utm_source=a&gclid=b", True),
                ("https://site.test/Page", False), ("https://www.site.test/page", False),
                ("https://site.test/page?id=1", False)):
            with self.subTest(url=url):
                self.change_meta("resources/ai-agents/second-note/", url=url)
                self.assertEqual("url is already listed" in run(self.root, "check")[1], repeated)

    def test_independent_problems_are_reported_together(self):
        self.change_meta(self.folder, url="https://site.test/same", type="nothing")
        second = "resources/ai-agents/second-note/"
        self.add(name="second-note", url="https://site.test/same", type="nothing", status="liked",
                 tags=["Bad Tag", "article", "x", "x", 3], title={"en": "Changed", "ko": "\uc81c\ubaa9"})
        self.replace(second + "README.md", "# Changed", "# Old title")
        self.assert_reports(
            (second + "meta.json", "type must be"), (second + "meta.json", "status must be"),
            (second + "meta.json", "url is already listed"), (second + "meta.json", "'Bad Tag' must be"),
            (second + "meta.json", "'article' is a type"), (second + "meta.json", "repeated item"),
            (second + "meta.json", "list of text"), (second + "README.md", "same as title.en"))

    def test_problems_next_to_a_placeholder_are_reported(self):
        self.add(name="second-note", url="https://site.test/first-note", status="liked", type="{{FILL: type}}")
        self.write("resources/ai-agents/second-note/README.md", self.read(
            "resources/ai-agents/second-note/README.md").replace("This is a test note.", "{{FILL: text}}", 1).replace(
                "## When to use it", "## When"))
        out = self.assert_reports(
            ("resources/ai-agents/second-note/meta.json", "placeholders"),
            ("resources/ai-agents/second-note/meta.json", "status must be"),
            ("resources/ai-agents/second-note/meta.json", "url is already listed"),
            ("resources/ai-agents/second-note/README.md", "placeholders"),
            ("resources/ai-agents/second-note/README.md", "level 2 headings"))
        self.assertNotIn("type must be", out)

    def test_problems_next_to_a_broken_taxonomy_or_topic_are_reported(self):
        self.add(topic="skills", name="second-note", url="https://site.test/first-note", added="soon")
        (self.root / "resources/skills").rename(self.root / "resources/skill")
        self.assert_reports(("resources/skill", "not a topic"),
                            ("resources/skill/second-note/meta.json", "added must be"),
                            ("resources/skill/second-note/meta.json", "url is already listed"))
        self.write("catalog/taxonomy.json", "{")
        out = self.assert_reports(("catalog/taxonomy.json", "invalid JSON"),
                                  ("resources/skill/second-note/meta.json", "added must be"))
        self.assertNotIn("not a topic", out)
        self.assertNotIn("type must be", out)

    def test_any_wrong_value_is_a_problem_with_a_path(self):
        surrogate = "\ud800"
        values = (None, True, 0, 1.5, "", " ", surrogate, "x" + surrogate, "a\nb", [], [None], [[]], [{}], [surrogate],
                  {}, {"en": None, "ko": 1}, {"en": "x" + surrogate, "ko": "\ud55c" + surrogate},
                  "https://site.test/" + surrogate, "https://" + surrogate + ".test/", "http://[", "http://a:b/")
        collection = self.add_collection()
        self.build()
        for path, fields in ((self.meta, library.RESOURCE_FIELDS),
                             (collection + "meta.json", library.COLLECTION_FIELDS)):
            original = self.read(path)
            for field in fields + ("extra" + surrogate, "extra\nline"):
                for value in values:
                    if (field, value) == ("authors", []):
                        continue
                    with self.subTest(path=path, field=field, value=value):
                        self.write(path, json.dumps(dict(json.loads(original), **{field: value})))
                        self.assert_wrong(path)
            for value in values:
                with self.subTest(path=path, value=value):
                    self.write(path, json.dumps(value))
                    self.assert_wrong(path)
            self.write(path, original)

        path = "catalog/taxonomy.json"
        original = self.read(path)
        self.write(path, original.replace('"ai-models"', "null", 1))
        code, _, err = run(self.root, "build")
        self.assertEqual(code, 1)
        self.assertIn(path + ": topics[1].id must be", err)
        self.write(path, original)
        shutil.rmtree(self.root / "resources")
        shutil.rmtree(self.root / "collections")
        self.build()
        self.assert_passes()
        for group in ("topics", "types", "statuses"):
            for value in values:
                with self.subTest(group=group, value=value):
                    self.write(path, json.dumps(dict(json.loads(original), **{group: value})))
                    self.assert_wrong(path)
                for field in ("id", "name", "description", "extra" + surrogate):
                    with self.subTest(group=group, field=field, value=value):
                        data = json.loads(original)
                        data[group][0][field] = value
                        self.write(path, json.dumps(data))
                        self.assert_wrong(path)

    def assert_wrong(self, path):
        """Every command must answer with a problem, not with a traceback."""
        loaded = library.Library(self.root)
        # The build command refuses to write when there is any catalog problem.
        self.assertIn(path, [item[0] for item in loaded.catalog_problems.items])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(library.command_check(loaded, argparse.Namespace(online=False)), 1)
        out.getvalue().encode("utf-8")
        self.assertIn("\n" + path + ": ", "\n" + out.getvalue())

    def test_deeply_nested_json(self):
        self.write(self.meta, "[" * 200000)
        self.assert_wrong(self.meta)

    def test_a_folder_in_place_of_a_generated_file(self):
        (self.root / "catalog/index.json").unlink()
        self.write("catalog/index.json/file.txt", "x")
        code, _, err = run(self.root, "build")
        self.assertEqual(code, 1)
        self.assertIn("Error: ", err)

    def test_missing_language(self):
        for name in ("README.md", "README.ko.md"):
            with self.subTest(name=name):
                original = self.read(self.folder + name)
                (self.root / self.folder / name).unlink()
                self.assert_reports((self.folder + name, "file is missing"))
                self.write(self.folder + name, original)
        (self.root / "CONTRIBUTING.ko.md").unlink()
        self.assert_reports(("CONTRIBUTING.ko.md", "file is missing"))

    def test_missing_link_between_languages(self):
        self.replace(self.folder + "README.ko.md", "[en](README.md)", "")
        self.assert_reports((self.folder + "README.ko.md", "does not link to README.md"))

    def test_headings_and_sections(self):
        name = self.folder + "README.md"
        original = self.read(name)
        self.replace(name, "## When to use it", "## When")
        self.assert_reports((name, "level 2 headings must be"))
        self.write(name, original.replace("## What it is\n\nThis is a test note.", "## What it is\n\n<!-- later -->"))
        self.assert_reports((name, "'What it is' is empty"))
        self.write(name, original.replace("# Notes on", "# Other notes on", 1))
        self.assert_reports((name, "same as title.en"))
        self.write(name, original + "\n# Another title\n")
        self.assert_reports((name, "exactly one level 1 heading"))

    def test_sections_without_content(self):
        name = self.folder + "README.md"
        original = self.read(name)
        for body in ("```\n```", "```python\n\n```", "~~~ text\n   \n~~~", "### Only a heading", "<br>",
                     "[x]: https://site.test/", "---", "- \n- ", "&nbsp;", "[](https://site.test/)", "` `"):
            with self.subTest(body=body):
                self.write(name, original.replace("This is a test note.", body, 1))
                self.assert_reports((name, "'What it is' is empty"))
        for body in ("```\nrun this\n```", "    run this", "`run`", "```\n<!-- shown -->\n```", "- item", "> quote"):
            with self.subTest(body=body):
                self.write(name, original.replace("This is a test note.", body, 1))
                self.assert_passes()

    def test_headings_that_are_not_sections(self):
        name = self.folder + "README.md"
        original = self.read(name)
        self.replace(name, "## When to use it", "<!-- note --> ## When to use it")
        self.assert_reports((name, "level 2 headings must be"))
        self.write(name, original)
        self.replace(name, "This is a test note.", "| a | b |\n| - | - |\n| c | d |\n---\n\n> ## Quoted\n\n- # Item")
        self.assert_passes()
        self.replace(name, "## When to use it", "When to use it\n---")
        self.assert_passes()

    def test_swapped_language(self):
        name = self.folder + "README.ko.md"
        self.replace(name, "시험용 메모입니다.", "This is English.")
        self.assert_reports((name, "'무엇인가' is not written in Korean"))
        name = self.folder + "README.md"
        self.replace(name, "This is a test note.", "한국어로 쓴 본문입니다.")
        self.assert_reports((name, "'What it is' is not written in English"))
        self.replace("README.ko.md", "시험용 라이브러리입니다.", "A test library.")
        self.assert_reports(("README.ko.md", "page is not written in Korean"))

    def test_broken_links_and_anchors(self):
        for link, message in (
                ("[x](missing.md)", "target does not exist"),
                ("[x](readme.md)", "target does not exist"),
                ("[x](../outside.md)", "target does not exist"),
                ("[x]: missing.md", "target does not exist"),
                ('<img src="missing.png">', "target does not exist"),
                ("[x]()", "no target"),
                ("[x](#nowhere)", "anchor does not exist"),
                ("[x](CONTRIBUTING.ko.md#없는-제목)", "anchor does not exist"),
                ("[x](file:///tmp/a)", "must be relative or use http")):
            with self.subTest(link=link):
                original = self.read("README.md")
                self.write("README.md", original + "\n" + link + "\n")
                self.assert_reports(("README.md:7", message))
                self.write("README.md", original)

    def test_working_links_and_code_are_accepted(self):
        self.write("README.md", self.read("README.md") + "\n".join((
            "", "## Same & same", "", "## Same & same", "", "[a](#same--same-1) [b](CONTRIBUTING.ko.md#자료-추가하기)",
            "[c](resources/) [d](/templates/resource/README.md) [e](https://site.test/x_(y)#z) `[f](gone.md)`",
            "", "```", "[g](gone.md)", "## Not a heading", "```", "")))
        self.assert_passes()

    def test_broken_links_over_several_lines(self):
        for link, line, message in (
                ("[some\ntext](missing.md)", 8, "target does not exist: missing.md"),
                ("[x](\nmissing.md\n'a title')", 8, "target does not exist: missing.md"),
                ('[x](missing.md "a\ntitle")', 7, "target does not exist: missing.md"),
                ("[x]:\n  missing.md\n  'title'", 8, "target does not exist: missing.md"),
                ("> [some\n> text](\n> missing.md)", 9, "target does not exist: missing.md"),
                ("- [some\n  text](missing.md)", 8, "target does not exist: missing.md"),
                ("[some\ntext](#nowhere)", 8, "anchor does not exist: #nowhere"),
                ("<a\n  class=x\n  href=missing.md>x</a>", 9, "target does not exist: missing.md"),
                ("a `code\nspan` [x](missing.md)", 8, "target does not exist: missing.md")):
            with self.subTest(link=link):
                original = self.read("README.md")
                self.write("README.md", original + "\n" + link + "\n")
                self.assert_reports(("README.md:{}:".format(line), message))
                self.write("README.md", original)

    def test_broken_html_links(self):
        for link in ("<a href=missing.md>x</a>", "<img alt=x src=missing.md>", "<A HREF = missing.md>x</A>",
                     '<a title="a > b" href=missing.md>x</a>', '<a id="x"href="missing.md">x</a>',
                     "<a href='missing.md'>x</a>"):
            with self.subTest(link=link):
                original = self.read("README.md")
                self.write("README.md", original + "\n" + link + "\n")
                self.assert_reports(("README.md:7", "target does not exist: missing.md"))
                self.write("README.md", original)

    def test_links_in_indented_code_are_accepted(self):
        for code in ("    [x](missing.md)", "\t[x](missing.md)", "    first\n\n    [x](missing.md)",
                     "- item\n\n      [x](missing.md)", "1. item\n\n       <a href=missing.md>",
                     ">     [x](missing.md)", "## Title\n    [x](missing.md)", "    ```\n\ntext",
                     "- ```\n  [x](missing.md)\n  ```", "`a\n[x](missing.md)`",
                     "```\n<!--\n```\n\n```\n[x](missing.md) -->\n```", "\\[x](missing.md)",
                     "<!--\n\n[x](missing.md)\n-->", "> quote\n\n>\n<!--\n[x](missing.md)\n-->", "Text[^1].\n\n[^1]: A footnote."):
            with self.subTest(code=code):
                original = self.read("README.md")
                self.write("README.md", original + "\n" + code + "\n")
                self.assert_passes()
                self.write("README.md", original)

    def test_indented_text_that_is_not_code(self):
        for text, line in (
                ("text\n    [x](missing.md)", 8), ("- item\n\n    [x](missing.md)", 9),
                ("1. a\n   - b\n\n     [x](missing.md)", 10), ("- a\n    - [x](missing.md)", 8),
                ("    code\n\n[x](missing.md)", 9), ("```\n<!--\n```\n\n[x](missing.md)\n\n-->", 11),
                ("- ```\n  code\n\n[x](missing.md)", 10), ("`<!--` [x](missing.md) `-->`", 7),
                ("text\n    <!--\n[x](missing.md)", 9), ("# A <!--\n[x](missing.md)\n\n-->", 8),
                ("> <!--\n\n[x](missing.md)", 9), ("<!-- a --> [x](missing.md)", 7), ("- <!--\n[x](missing.md)", 8),
                ("a ` b\n| a | b |\n| - | - |\n| ` | [x](missing.md) |", 10)):
            with self.subTest(text=text):
                original = self.read("README.md")
                self.write("README.md", original + "\n" + text + "\n")
                self.assert_reports(("README.md:{}:".format(line), "target does not exist: missing.md"))
                self.write("README.md", original)

    def test_broken_links_in_footnotes(self):
        original = self.read("README.md")
        for text, line in (
                ("[^1]: Note.\n\n    [x](missing.md)", 9), ("[^long-name]:\n    [x](missing.md)", 8),
                ("[^1]: Note.\n\n    - item\n\n      [x](missing.md)", 11), ("[^1]: [x](missing.md)", 7),
                ("> [^1]: Note.\n>\n>     [x](missing.md)", 9)):
            with self.subTest(text=text):
                self.write("README.md", original + "\n" + text + "\n")
                self.assert_reports(("README.md:{}:".format(line), "target does not exist: missing.md"))
        self.write("README.md", original + "\n[^1]: Note.\n\n        [x](missing.md)\n\nEnd.\n\n    [x](missing.md)\n")
        self.assert_passes()

    def test_broken_links_with_nested_brackets(self):
        original = self.read("README.md")
        for target in ("missing_((a)).md", "missing_(a(b(c)d)e).md", "a(b)(c(d)).md", "missing_(\\(a).md",
                       "(" * 32 + "a" + ")" * 32):
            with self.subTest(target=target):
                self.write("README.md", original + "\n[x](" + target + ")\n")
                self.assert_reports(("README.md:7", "target does not exist"))

    def test_anchors_of_headings_with_markup(self):
        original = self.read("README.md")
        for heading, anchor, wrong in (
                ("A &amp; B", "a--b", "a-amp-b"), ("Caf&eacute; &#35;1", "caf\u00e9-1", "cafeacute-351"),
                ("See [the docs][ref] now", "see-the-docs-now", "see-the-docsref-now"),
                ("See [the docs][REF]", "see-the-docs", "see-the-docsref"), ("See [ref][]", "see-ref", "see"),
                ("See [ref]", "see-ref", "see"), ("See [this][none]", "see-thisnone", "see-this"),
                ("Use `&amp;` and `<br>`", "use-amp-and-br", "use--and-"), ("An _important_ snake_case_name",
                 "an-important-snake_case_name", "an-_important_-snake_case_name"),
                ("[x](https://site.test/a_((b))) y", "x-y", "x-y-"),
                ("[`one`](https://site.test/ '`two`') `three`", "one-three", "one-two"),
                ("[x](https://site.test/ '`one`') `two` 0 `three`", "x-two-0-three", "x-one-0-two")):
            with self.subTest(heading=heading):
                text = original + "\n## " + heading + "\n\n[ref]: https://site.test/\n\n[a](#{})\n"
                self.write("README.md", text.format(anchor))
                self.assert_passes()
                self.write("README.md", text.format(wrong))
                self.assert_reports(("README.md:11", "anchor does not exist"))

    def test_control_characters_in_a_page(self):
        original = self.read("README.md")
        for text, line in (("## A \0 b", 7), ("## `a` \0 `b` \0000\0", 7), ("## `a\0b`", 7), ("A\n===\n\nb \0", 10),
                           ("text\x0btext", 7), ("```\n\x1b[0m\n```", 8), ("a\u2028b", 7)):
            with self.subTest(text=text):
                self.write("README.md", original + "\n" + text + "\n\n[a](#none)\n")
                self.assert_reports(("README.md:{}:".format(line), "control character"),
                                    ("README.md", "anchor does not exist: #none"))
        self.write("README.md", original + "\na\tb\r\n")
        self.assert_passes()

    def test_collection_mistakes(self):
        folder = self.add_collection()
        self.build()
        self.assert_passes()
        self.change_meta(folder, resources=["first-note", "no-such-note"])
        self.assert_reports((folder + "meta.json", "'no-such-note' does not exist"))
        self.change_meta(folder, resources=[])
        self.assert_reports((folder + "meta.json", "at least one item"))
        self.change_meta(folder, resources=["first-note"])
        self.replace(folder + "README.md", "[note](../../resources/ai-agents/first-note/README.md)", "it")
        self.assert_reports((folder + "README.md", "does not link to the resource 'first-note'"))

    def test_stale_generated_files(self):
        self.change_meta(self.folder, status="outdated")
        self.assert_reports(("catalog/index.json", "out of date"), ("resources/ai-agents/README.ko.md", "out of date"))
        self.build()
        self.assert_passes()
        (self.root / "collections/README.ko.md").unlink()
        self.assert_reports(("collections/README.ko.md", "missing or out of date"))

    def test_windows_line_endings_are_not_stale(self):
        for name in ("resources/README.md", "catalog/index.json"):
            self.write(name, self.read(name).replace("\n", "\r\n"))
        self.assert_passes()

    def test_unknown_folders_and_files(self):
        self.write("resources/ai-agent/README.md", "x")
        self.write("resources/ai-agents/Bad_Name/meta.json", "{}")
        self.write(self.folder + "copy.txt", "x")
        self.assert_reports(
            ("resources/ai-agent:", "not a topic"), ("resources/ai-agents/Bad_Name", "folder name must be"),
            (self.folder + "copy.txt", "unexpected file"))

    def test_symbolic_links(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        try:
            (self.root / "collections/linked").symlink_to(outside, target_is_directory=True)
            (self.root / "linked.md").symlink_to(self.root / "README.md")
        except OSError as error:
            self.skipTest("symbolic links are not available: {}".format(error))
        self.assert_reports(("collections/linked", "symbolic links"), ("linked.md", "symbolic links"))
        for arguments in (("build",), ("new", "skills", "note"), ("new-collection", "linked")):
            self.assertEqual(run(self.root, *arguments)[0], 1)
        self.assertEqual(list(outside.iterdir()), [])

    def test_files_that_are_not_utf8(self):
        (self.root / "picture.png").write_bytes(b"\x89PNG\xff\xfe")
        self.assert_reports(("picture.png", "not UTF-8"))

    def test_private_content(self):
        # The samples are put together here, so that this file passes the same check.
        at = "@"
        samples = {
            "home folder": ["/" + "Users/someone/notes", "/" + "home/someone", "file:///" + "Users/someone",
                            "C:" + "\\Users\\someone", "C:" + "\\\\Users\\\\someone"],
            "email address": ["someone" + at + "site.test", "someone%40" + "site.test"],
            "a private key": ["-----BEGIN " + "OPENSSH PRIVATE KEY-----", "-----BEGIN " + "PRIVATE KEY-----"],
            "an AWS access key": ["AKIA" + "ABCDEFGHIJKLMNOP"],
            "a GitHub token": ["ghp_" + "a1" * 18, "github_pat_" + "a1" * 15],
            "a GitLab token": ["glpat-" + "a1" * 10],
            "an API key": ["sk-" + "aB3" * 10, "sk-proj-" + "aB3" * 10],
            "a Stripe key": ["sk_live_" + "a1" * 10],
            "a Slack token": ["xoxb-" + "1234567890-abc"],
            "a Slack webhook": ["https://hooks.slack.com/" + "services/T0000/B0000/xxxx"],
            "a Google API key": ["AIza" + "a" * 35],
            "a Hugging Face token": ["hf_" + "a" * 34],
            "an npm token": ["npm_" + "a" * 36],
            "a JSON Web Token": ["eyJ" + "a" * 12 + ".eyJ" + "b" * 12 + "." + "c" * 12],
            "a Telegram bot token": ["123456789:" + "AA" + "b" * 33],
        }
        self.assertEqual({label for label, _ in library.SECRETS} - set(samples), set())
        for label, values in samples.items():
            for value in values:
                with self.subTest(value=value):
                    self.write("notes.txt", "first line\nsee {} here\n".format(value))
                    out = self.assert_reports(("notes.txt:2", label))
                    self.assertNotIn(value, out)

    def test_private_names(self):
        email, token = "someone" + "@site.test", "ghp_" + "a1" * 18
        for name, shown, label in (
                (email + ".txt", "[hidden]", "email address"), ("docs/" + token + "/a/b.txt", "docs/[hidden]:", "a GitHub token"),
                (self.folder + email, self.folder + "[hidden]", "email address")):
            with self.subTest(label=label, shown=shown):
                self.write(name, "text\n")
                out = self.assert_reports((shown, "file or folder name"), (shown, label))
                self.assertNotIn(email, out)
                self.assertNotIn(token, out)
                (self.root / name).unlink()
        (self.root / (email + ".png")).write_bytes(b"\xff\xfe")
        out = self.assert_reports(("[hidden]", "email address"), ("[hidden]", "not UTF-8"))
        self.assertNotIn(email, out)

    def test_private_values_are_hidden_in_other_problems(self):
        email = "someone" + "@site.test"
        self.write("README.md", self.read("README.md") + "\n[x](" + email + ")\n")
        self.change_meta(self.folder, tags=[email])
        out = self.assert_reports(("README.md:7", "target does not exist"), (self.meta, "kebab-case"))
        self.assertNotIn(email, out)

    def test_public_content_is_accepted(self):
        at = "@"
        self.write("notes.txt", "\n".join((
            "noreply" + at + "site.test", "1+name" + at + "users.noreply.github.com",
            "git" + at + "github.com:owner/project.git", "https://site.test/home/page", "https://site.test/" + at + "name",
            "sk-learn-pipeline-for-beginners", "/Users/<name>/notes")))
        self.assert_passes()


class SearchTest(TemporaryLibrary):
    def setUp(self):
        super().setUp()
        self.add(name="memory-note", title={"en": "Agent Memory", "ko": "에이전트의 기억"},
                 authors=["José Kim"], tags=["recall"], status="tried")
        self.add(topic="skills", name="skill-note", type="video", title={"en": "Writing Skills", "ko": "스킬 쓰기"},
                 summary={"en": "It shows a short talk.", "ko": "짧은 발표입니다."}, tags=["writing"])

    def search(self, *arguments):
        code, out, err = run(self.root, "search", "--json", *arguments)
        self.assertEqual(code, 0, err)
        return [item["id"] for item in json.loads(out)]

    def test_words_in_both_languages(self):
        for words, expected in (
                (["agent"], ["memory-note"]), (["MEMORY", "agent"], ["memory-note"]), (["agent talk"], []),
                (["기억"], ["memory-note"]), (["발표", "writing"], ["skill-note"]), (["recall"], ["memory-note"]),
                (["josé"], ["memory-note"]), (["note"], []),
                ([unicodedata.normalize("NFD", "에이전트")], ["memory-note"])):
            with self.subTest(words=words):
                self.assertEqual(self.search(*words), expected)

    def test_decomposed_korean_in_a_resource(self):
        self.change_meta("resources/skills/skill-note/", title={
            "en": "Writing Skills", "ko": unicodedata.normalize("NFD", "스킬 쓰기")})
        self.assertEqual(self.search("스킬"), ["skill-note"])

    def test_filters(self):
        for arguments, expected in (
                (["--topic", "skills"], ["skill-note"]), (["--type", "video"], ["skill-note"]),
                (["--tag", "recall"], ["memory-note"]), (["--status", "tried"], ["memory-note"]),
                (["--topic", "skills", "agent"], []), (["agent", "--type", "article", "memory"], ["memory-note"]),
                ([], ["memory-note", "skill-note"])):
            with self.subTest(arguments=arguments):
                self.assertEqual(self.search(*arguments), expected)
        for option in ("--topic", "--type", "--status"):
            self.assertEqual(run(self.root, "search", option, "nothing")[0], 1)
        self.assertEqual(run(self.root, "search", "agent", "--unknown")[0], 2)

    def test_text_output(self):
        code, out, _ = run(self.root, "search", "기억")
        self.assertEqual(code, 0)
        for text in ("1 resource found.", "Agent Memory", "에이전트의 기억", "https://site.test/memory-note",
                     "resources/ai-agents/memory-note/README.ko.md"):
            self.assertIn(text, out)
        code, out, _ = run(self.root, "search", "nothing")
        self.assertEqual((code, out), (0, "0 resources found.\n"))


class OnlineTest(TemporaryLibrary):
    def setUp(self):
        super().setUp()

        class Handler(http.server.BaseHTTPRequestHandler):
            requests = []

            def do_GET(self):
                self.requests.append(self.path)
                if self.path == "/moved":
                    self.send_response(302)
                    self.send_header("Location", "/ok")
                else:
                    self.send_response({"/missing": 404, "/refused": 403, "/busy": 429}.get(self.path, 200))
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *arguments):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.requests = Handler.requests
        self.address = "http://127.0.0.1:{}".format(server.server_port)

    def test_results(self):
        for name in ("ok", "moved", "refused", "busy"):
            self.add(name=name + "-note", url="{}/{}".format(self.address, name))
        self.add(name="korean-note", url=self.address + "/한글")
        self.build()
        self.assert_passes()
        self.assertEqual(self.requests, [])
        code, out, err = run(self.root, "check", "--online")
        self.assertEqual(code, 0, out + err)
        self.assertIn("refused-note/meta.json: the site refused the check (HTTP 403)", err)
        self.assertIn("busy-note/meta.json: the site refused the check (HTTP 429)", err)
        self.assertEqual(err.count("Warning"), 2)

        self.add(name="missing-note", url=self.address + "/missing")
        self.add(name="closed-note", url="http://127.0.0.1:1/")
        self.build()
        code, out, _ = run(self.root, "check", "--online")
        self.assertEqual(code, 1)
        self.assertIn("missing-note/meta.json: url does not open (HTTP 404)", out)
        self.assertIn("closed-note/meta.json: url does not open", out)
        self.assertIn("2 problems found.", out)


class RepositoryTest(unittest.TestCase):
    """The files that people edit by hand in this repository agree with each other."""

    @staticmethod
    def read(name):
        return (REPOSITORY / name).read_text(encoding="utf-8")

    def test_repository_passes_its_own_check(self):
        before = snapshot(REPOSITORY)
        code, out, err = run(REPOSITORY, "check")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(snapshot(REPOSITORY), before)

    def test_taxonomy_order(self):
        taxonomy = json.loads(self.read("catalog/taxonomy.json"))
        self.assertEqual([item["id"] for item in taxonomy["topics"]], TOPICS)
        self.assertEqual([item["id"] for item in taxonomy["types"]], TYPES)
        self.assertEqual([item["id"] for item in taxonomy["statuses"]], ["listed", "read", "tried", "outdated"])

    def test_readme_follows_the_taxonomy(self):
        taxonomy = json.loads(self.read("catalog/taxonomy.json"))
        for lang, page in library.PAGES.items():
            text = self.read(page)
            self.assertEqual(re.findall(r"^\| \[(.+?)\]\(resources/([a-z-]+)/{}\) \| (.+) \|$".format(
                re.escape(page)), text, re.M), [
                    (item["name"][lang], item["id"], item["description"][lang]) for item in taxonomy["topics"]])
            self.assertEqual(re.findall(r"^\| (.+) \(`([a-z]+)`\) \| (.+) \|$", text, re.M), [
                (item["name"][lang], item["id"], item["description"][lang]) for item in taxonomy["statuses"]])
            self.assertIn(", ".join("`{}`".format(name) for name in TYPES), text)

    def test_issue_form_follows_the_taxonomy(self):
        form = self.read(".github/ISSUE_TEMPLATE/suggest-resource.yml")
        taxonomy = json.loads(self.read("catalog/taxonomy.json"))
        for group, field in (("topics", "topic"), ("types", "type")):
            block = form.split("    id: {}\n".format(field))[1].split("    validations:")[0]
            self.assertEqual(re.findall(r"^        - (.+)$", block, re.M), [
                "{} / {}".format(item["name"]["en"], item["name"]["ko"]) for item in taxonomy[group]])

    def test_both_languages_show_the_same_commands(self):
        for name in ("README", "CONTRIBUTING"):
            commands = [
                re.findall(r"^ *(?:python3|git|cd) .*$|`python3 [^`]*`", self.read(name + suffix), re.M)
                for suffix in (".md", ".ko.md")]
            self.assertTrue(commands[0])
            self.assertEqual(commands[0], commands[1])

    def test_skipped_names_match_gitignore(self):
        ignored = {line.rstrip("/") for line in self.read(".gitignore").splitlines() if line}
        self.assertEqual(ignored | {".git"}, library.SKIPPED_NAMES)


if __name__ == "__main__":
    unittest.main()
