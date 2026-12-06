#!/usr/bin/env bash
set -euo pipefail

cd /workspace

cat << 'EOF' > /tmp/solution.patch
diff --git a/src/click/decorators.py b/src/click/decorators.py
index bcf8906..5e09e5e 100644
--- a/src/click/decorators.py
+++ b/src/click/decorators.py
@@ -415,6 +415,7 @@ def version_option(
     package_name: t.Optional[str] = None,
     prog_name: t.Optional[str] = None,
     message: t.Optional[str] = None,
+    uppercase: bool = False,
     **kwargs: t.Any,
 ) -> t.Callable[[FC], FC]:
     """Add a ``--version`` option which immediately prints the version
@@ -505,8 +506,11 @@ def version_option(
                 f"Could not determine the version for {package_name!r} automatically."
             )
 
+        formatted_message = message % {"prog": prog_name, "package": package_name, "version": version}
+        if uppercase:
+            formatted_message = formatted_message.upper()
         echo(
-            message % {"prog": prog_name, "package": package_name, "version": version},
+            formatted_message,
             color=ctx.color,
         )
         ctx.exit()

warning: in the working copy of 'src/click/decorators.py', LF will be replaced by CRLF the next time Git touches it
EOF

git apply /tmp/solution.patch
