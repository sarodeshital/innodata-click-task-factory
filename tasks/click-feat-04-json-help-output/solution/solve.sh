#!/usr/bin/env bash
set -euo pipefail

cd /workspace

cat << 'EOF' > /tmp/solution.patch
diff --git a/src/click/formatting.py b/src/click/formatting.py
index ddd2a2f..55ab288 100644
--- a/src/click/formatting.py
+++ b/src/click/formatting.py
@@ -279,6 +279,12 @@ class HelpFormatter:
         """Returns the buffer contents."""
         return "".join(self.buffer)
 
+    def write_json_summary(self, rows: t.Sequence[t.Tuple[str, str]]) -> str:
+        """Returns a JSON-serialized summary of rows (options/arguments)."""
+        import json
+        data = [{"term": first, "help": second} for first, second in rows]
+        return json.dumps(data)
+
 
 def join_options(options: t.Sequence[str]) -> t.Tuple[str, bool]:
     """Given a list of option strings this joins them in the most appropriate

warning: in the working copy of 'src/click/formatting.py', LF will be replaced by CRLF the next time Git touches it
EOF

git apply /tmp/solution.patch
