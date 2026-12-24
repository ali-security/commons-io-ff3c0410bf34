# Prints every test Surefire skipped, one line per test with its reason, so the
# CI log states why each skipped test did not run. For a JUnit assumption that
# carries no message, the assume... guard line from the test's source is shown
# as the reason.
import glob
import os
import re
import xml.etree.ElementTree as ET


def assumption_guard(cls, name):
    path = os.path.join("src", "test", "java", *cls.split(".")) + ".java"
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for i, line in enumerate(lines):
        if re.search(r"void\s+" + re.escape(name) + r"\s*\(", line):
            guards = []
            for body in lines[i + 1:i + 40]:
                if re.match(r"^    }", body):
                    break
                if re.search(r"\bassume[A-Z]\w*\s*\(", body):
                    guards.append(body.strip())
            return "; ".join(guards)
    return ""


count = 0
for report in sorted(glob.glob("target/surefire-reports/TEST-*.xml")):
    for tc in ET.parse(report).getroot().iter("testcase"):
        skipped = tc.find("skipped")
        if skipped is None:
            continue
        count += 1
        cls, name = tc.get("classname"), tc.get("name")
        reason = (skipped.get("message") or "").strip()
        if not reason or reason == "Assumption failed: assumption is not true":
            guard = assumption_guard(cls, name)
            if guard:
                reason = "%s -- guard not met on this JVM/OS: %s" % (reason or "assumption failed", guard)
        print("SKIPPED %s.%s: %s" % (cls, name, reason or "skipped (no reason recorded)"))
print("Skipped tests total: %d" % count)
