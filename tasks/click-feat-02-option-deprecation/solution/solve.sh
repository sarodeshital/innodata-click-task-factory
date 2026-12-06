#!/usr/bin/env bash
set -euo pipefail

cd /workspace

cat << 'EOF' > /tmp/solution.patch
diff --git a/src/click/decorators.py b/src/click/decorators.py
index bcf8906..b0325d2 100644
--- a/src/click/decorators.py
+++ b/src/click/decorators.py
@@ -361,6 +361,24 @@ def option(
     if cls is None:
         cls = Option
 
+    deprecated = attrs.pop("deprecated", None)
+    if deprecated is not None:
+        existing_callback = attrs.get("callback")
+        param_name = param_decls[0] if param_decls else "option"
+        if isinstance(deprecated, str):
+            msg = deprecated
+        else:
+            msg = f"Option {param_name} is deprecated."
+
+        def deprecated_callback(ctx: Context, param: Parameter, value: t.Any) -> t.Any:
+            import warnings
+            warnings.warn(msg, DeprecationWarning, stacklevel=2)
+            if existing_callback is not None:
+                return existing_callback(ctx, param, value)
+            return value
+
+        attrs["callback"] = deprecated_callback
+
     def decorator(f: FC) -> FC:
         _param_memo(f, cls(param_decls, **attrs))
         return f

warning: in the working copy of 'src/click/decorators.py', LF will be replaced by CRLF the next time Git touches it
EOF

git apply /tmp/solution.patch
