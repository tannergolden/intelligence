"""Tests for the setup script, each with a repository, a key and an empty home folder of its own.

What this script accepts runs on the owner's computer without anyone looking, so most of these offer
it a release that it has to refuse. Stand-ins take the place of the two programs only macOS has.
"""

import os
import plistlib
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SETUP = Path(__file__).resolve().parents[1] / ".agents" / "setup"
SCRIPT = (SETUP / "setup.sh").read_text(encoding="utf-8")
SOURCE = "https://github.com/tannergolden/intelligence.git"
# It leaves its mark, and does the two things that setup.sh counts on.
INSTALLER = """import pathlib, shutil, sys
here = pathlib.Path.home() / ".agents" / "setup"
(pathlib.Path.home() / ("ran-" + sys.argv[1])).touch()
shutil.copy(pathlib.Path(__file__).with_name("setup.sh"), here / "setup.sh")
(here / "version").write_text(sys.argv[1] + "\\n")
"""
NEEDED = ("cat", "dirname", "grep", "mkdir", "mv", "rm", "sh")
NOTICE = "The Universal Rules Are Missing"
RULE_FILES = (
    ".claude/CLAUDE.md",
    ".codex/AGENTS.md",
    ".copilot/copilot-instructions.md",
    ".gemini/AGENTS.md",
)
# It notes each call, and `print` finds the job only once `bootstrap` has run.
LAUNCHCTL = """#!/bin/sh
echo "$@" >> "$HOME/launchctl"
[ "$1" != print ] || grep -q bootstrap "$HOME/launchctl"
"""
OSASCRIPT = '#!/bin/sh\necho "$2" >> "$HOME/notifications"\n'


class Update(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.home = self.folder / "home"
        self.here = self.home / ".agents" / "setup"
        self.repository = self.folder / "repository"
        self.programs = self.folder / "programs"
        for path in (self.home, self.programs):
            path.mkdir()
        for name, text in (("launchctl", LAUNCHCTL), ("osascript", OSASCRIPT)):
            (self.programs / name).write_text(text, encoding="utf-8")
            (self.programs / name).chmod(0o755)
        self.owner, self.stranger = self.key("owner"), self.key("stranger")
        self.git("init", "--quiet", "--object-format=sha256", str(self.repository), at=self.folder)
        signer = SCRIPT.split("SIGNER='")[1].split("'")[0]
        public = " ".join(self.owner.with_suffix(".pub").read_text("utf-8").split()[:2])
        self.script = SCRIPT.replace(SOURCE, self.repository.as_uri()).replace(signer, public)

    def key(self, name):
        path = self.folder / name
        make = ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", name, "-f", str(path)]
        subprocess.run(make, check=True)
        return path

    def environment(self):
        nobody = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
        for who in ("AUTHOR", "COMMITTER"):
            nobody |= {f"GIT_{who}_NAME": "Test", f"GIT_{who}_EMAIL": "test@example.com"}
        return {"HOME": str(self.home), "PATH": f"{self.programs}:{os.environ['PATH']}", **nobody}

    def git(self, *words, at=None):
        run = ["git", "-C", str(at or self.repository), *words]
        subprocess.run(run, check=True, env=self.environment(), capture_output=True)

    def release(self, version, key=None, installer=INSTALLER):
        """Commit an installer, and tag it, signed when a key is given."""
        setup = self.repository / ".agents" / "setup"
        setup.mkdir(parents=True, exist_ok=True)
        (setup / "install.py").write_text(installer, encoding="utf-8")
        (setup / "setup.sh").write_text(f"{self.script}# {version}\n", encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "--quiet", "--allow-empty", "--message", version)
        signed = ["-c", "gpg.format=ssh", "-c", f"user.signingKey={key}"]
        self.git(*(signed if key else ()), "tag", "-s" if key else "-a", "-m", version, version)

    def update(self, *words, script=None):
        """Run the script, and check that it exits 0, since a failing one can stop a session."""
        done = subprocess.run(
            ["/bin/sh", "-s", *words],
            input=script or self.script,
            env=self.environment(),
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, done.returncode, done.stderr)
        return done

    def installed(self):
        return sorted(path.name[4:] for path in self.home.glob("ran-*"))

    def notified(self):
        notes = self.home / "notifications"
        return notes.read_text(encoding="utf-8") if notes.exists() else ""

    def calls(self):
        return (self.home / "launchctl").read_text(encoding="utf-8")

    def refuses(self, reason, installed=()):
        self.assertIn(reason, self.update().stderr)
        self.assertIn(reason, self.notified())
        self.assertEqual(list(installed), self.installed())


class Updating(Update):
    def test_the_first_run_installs_the_latest_release_and_schedules_itself(self):
        self.release("v1.9.0", self.owner)
        self.release("v1.10.0", self.owner)
        done = self.update()
        self.assertEqual("", done.stderr)
        self.assertEqual(["v1.10.0"], self.installed())
        self.assertTrue((self.here / "setup.sh").read_text("utf-8").endswith("# v1.10.0\n"))
        job = self.home / "Library" / "LaunchAgents" / "universal-rules.plist"
        plan = plistlib.loads(job.read_bytes())
        self.assertEqual(["/bin/sh", str(self.here / "setup.sh")], plan["ProgramArguments"])
        self.assertEqual({"Hour": 9, "Minute": 0}, plan["StartCalendarInterval"])
        self.assertIn(f"bootstrap gui/{os.getuid()} {job}", self.calls())
        self.assertEqual("", self.notified())

    def test_a_second_run_puts_things_right_and_schedules_itself_only_once(self):
        self.release("v1.0.0", self.owner)
        self.update()
        (self.home / "ran-v1.0.0").unlink()
        self.assertEqual("", self.update().stderr)
        self.assertEqual(["v1.0.0"], self.installed())
        self.assertEqual(1, self.calls().count("bootstrap"))

    def test_a_later_release_is_installed_by_the_copy_it_keeps(self):
        self.release("v1.0.0", self.owner)
        self.update()
        self.release("v1.0.1", self.owner)
        kept = ["/bin/sh", str(self.here / "setup.sh")]
        done = subprocess.run(kept, env=self.environment(), capture_output=True, text=True)
        self.assertEqual("", done.stderr)
        self.assertEqual(["v1.0.0", "v1.0.1"], self.installed())
        self.assertTrue((self.here / "setup.sh").read_text("utf-8").endswith("# v1.0.1\n"))

    def test_a_candidate_is_passed_over(self):
        self.release("v1.0.0", self.owner)
        self.release("v1.1.0-rc.1", self.owner)
        self.update()
        self.assertEqual(["v1.0.0"], self.installed())

    def test_it_works_where_git_signs_with_another_program(self):
        self.release("v1.0.0", self.owner)
        settings = self.folder / "settings"
        settings.write_text('[gpg]\n\tformat = ssh\n[gpg "ssh"]\n\tprogram = /usr/bin/false\n')
        self.update(script=f"export GIT_CONFIG_GLOBAL='{settings}'\n{self.script}")
        self.assertEqual(["v1.0.0"], self.installed())

    def test_an_older_release_that_is_asked_for_stays_until_the_next_run(self):
        self.release("v1.0.0", self.owner)
        self.release("v1.1.0", self.owner)
        self.update()
        self.assertEqual("", self.update("v1.0.0").stderr)
        self.assertEqual("v1.0.0", (self.here / "version").read_text("utf-8").strip())
        self.update()
        self.assertEqual("v1.1.0", (self.here / "version").read_text("utf-8").strip())


class ACandidate(Update):
    def test_one_that_is_asked_for_stays_until_the_release_it_became(self):
        self.release("v1.0.0", self.owner)
        self.release("v1.1.0-rc.1", self.owner)
        self.update("v1.1.0-rc.1")
        self.assertEqual(["v1.1.0-rc.1"], self.installed())
        self.assertEqual("", self.update().stderr)
        self.assertEqual(["v1.1.0-rc.1"], self.installed())
        self.release("v1.1.0", self.owner)
        self.update()
        self.assertEqual(["v1.1.0", "v1.1.0-rc.1"], self.installed())

    def test_one_before_the_first_release_stays_too(self):
        self.release("v1.0.0-rc.1", self.owner)
        self.update("v1.0.0-rc.1")
        self.assertEqual("", self.update().stderr)
        self.assertEqual("", self.notified())

    def test_one_that_another_key_signed_is_refused_too(self):
        self.release("v1.1.0-rc.1", self.stranger)
        self.assertIn("is not signed by the owner's key", self.update("v1.1.0-rc.1").stderr)
        self.assertEqual([], self.installed())


class Refusing(Update):
    def test_a_release_that_nobody_signed(self):
        self.release("v1.0.0")
        self.refuses("v1.0.0 is not signed")

    def test_a_tag_that_is_only_a_name(self):
        self.release("v1.0.0", self.owner)
        self.git("tag", "v1.0.1")
        self.refuses("v1.0.1 is not signed")

    def test_a_release_that_another_key_signed(self):
        self.release("v1.0.0", self.owner)
        self.update()
        self.release("v1.0.1", self.stranger)
        self.refuses("v1.0.1 is not signed by the owner's key", ["v1.0.0"])

    def test_an_old_release_under_a_later_number(self):
        self.release("v1.0.0", self.owner)
        self.git("update-ref", "refs/tags/v2.0.0", "refs/tags/v1.0.0")
        self.refuses("v2.0.0 is another tag, renamed")

    def test_a_tag_that_somebody_else_moved(self):
        self.release("v1.0.0", self.owner)
        self.update()
        self.git("tag", "--delete", "v1.0.0")
        self.release("v1.0.0", self.stranger)
        self.refuses("v1.0.0 is not signed by the owner's key", ["v1.0.0"])

    def test_a_refused_release_is_forgotten_once_it_is_withdrawn(self):
        self.release("v1.0.0", self.owner)
        self.release("v1.0.1", self.stranger)
        self.refuses("v1.0.1 is not signed by the owner's key")
        self.git("tag", "--delete", "v1.0.1")
        self.update()
        self.assertEqual(["v1.0.0"], self.installed())

    def test_an_older_release_than_the_one_here(self):
        self.release("v1.9.0", self.owner)
        self.here.mkdir(parents=True)
        (self.here / "version").write_text("v1.10.0\n", encoding="utf-8")
        self.refuses("older than v1.10.0 here")

    def test_a_repository_without_a_release(self):
        self.release("v1.0.0-rc.1", self.owner)
        self.refuses("There is no release yet")

    def test_an_installer_that_fails_is_reported(self):
        self.release("v1.0.0", self.owner, installer="raise SystemExit(1)\n")
        self.refuses("v1.0.0 could not be installed in full")


class TakingItOut(Update):
    def test_it_stops_the_daily_run(self):
        self.release("v1.0.0", self.owner)
        self.update()
        (self.here / "install.py").write_text("", encoding="utf-8")
        self.update("remove")
        self.assertFalse((self.home / "Library/LaunchAgents/universal-rules.plist").exists())
        self.assertIn(f"bootout gui/{os.getuid()}/universal-rules", self.calls())
        self.assertEqual("", self.notified())


class Offline(Update):
    def test_a_short_time_offline_is_no_news_and_two_weeks_are(self):
        self.release("v1.0.0", self.owner)
        self.update()
        self.repository.rename(self.folder / "away")
        self.assertIn("the next run tries again", self.update().stderr)
        self.assertEqual("", self.notified())
        long_ago = time.time() - 16 * 24 * 60 * 60
        os.utime(self.here / "checked", (long_ago, long_ago))
        self.refuses("GitHub could not be read for two weeks", ["v1.0.0"])


class InACloud(Update):
    """Nobody sees a notification there, so the agent has to be told."""

    def setUp(self):
        super().setUp()
        for program in self.programs.iterdir():
            program.unlink()

    def rules(self):
        return {name: (self.home / name).read_text(encoding="utf-8") for name in RULE_FILES}

    def test_a_failure_leaves_one_notice_above_what_was_there(self):
        own = self.home / RULE_FILES[0]
        own.parent.mkdir()
        own.write_text("My own line.\n", encoding="utf-8")
        self.update()
        self.update()
        for name, text in self.rules().items():
            with self.subTest(file=name):
                self.assertEqual(1, text.count(NOTICE))
        self.assertTrue(own.read_text("utf-8").endswith("END -->\n\nMy own line.\n"))

    def test_the_rules_that_are_there_stay(self):
        for name in RULE_FILES:
            (self.home / name).parent.mkdir()
            (self.home / name).write_text("- SEC-001: a rule\n", encoding="utf-8")
        self.update()
        self.assertEqual({"- SEC-001: a rule\n"}, set(self.rules().values()))

    def test_a_missing_program_is_named(self):
        words = [f"ln -s \"$(command -v {name})\" '{self.programs}/'" for name in NEEDED]
        subprocess.run(["/bin/sh", "-c", ";".join(words)], check=True)
        script = f"PATH='{self.programs}'\n{self.script}"
        self.assertIn("git is missing", self.update(script=script).stderr)
        self.assertIn(NOTICE, self.rules()[RULE_FILES[0]])

    def test_the_real_installer_takes_over_from_the_notice(self):
        self.update()
        self.assertIn(NOTICE, self.rules()[RULE_FILES[0]])
        shutil.copytree(SETUP.parent, self.repository / ".agents")
        real = (SETUP / "install.py").read_text(encoding="utf-8")
        self.release("v1.0.0", self.owner, installer=real)
        self.assertEqual("", self.update().stderr)
        for name, text in self.rules().items():
            with self.subTest(file=name):
                self.assertNotIn(NOTICE, text)
                self.assertIn("SEC-001", text)
        self.assertEqual("v1.0.0\n", (self.here / "version").read_text(encoding="utf-8"))
        kept = (self.here / "setup.sh").read_text(encoding="utf-8")
        self.assertIn("removed", self.update("remove", script=kept).stdout)
        self.assertFalse((self.home / ".agents").exists())
        self.assertFalse((self.home / RULE_FILES[0]).exists())


if __name__ == "__main__":
    unittest.main()
