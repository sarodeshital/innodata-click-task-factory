#!/usr/bin/env bash
set -euo pipefail

cd /workspace

cat << 'EOF' > /tmp/solution.patch
diff --git a/src/click/decorators.py b/src/click/decorators.py
index bcf8906..1e3d83b 100644
--- a/src/click/decorators.py
+++ b/src/click/decorators.py
@@ -313,7 +313,7 @@ def _param_memo(f: t.Callable[..., t.Any], param: Parameter) -> None:
 
 
 def argument(
-    *param_decls: str, cls: t.Optional[t.Type[Argument]] = None, **attrs: t.Any
+    *param_decls: str, cls: t.Optional[t.Type[Argument]] = None, transform: t.Optional[t.Callable[[t.Any], t.Any]] = None, **attrs: t.Any
 ) -> t.Callable[[FC], FC]:
     """Attaches an argument to the command.  All positional arguments are
     passed as parameter declarations to :class:`Argument`; all keyword
@@ -333,6 +333,14 @@ def argument(
     if cls is None:
         cls = Argument
 
+    if transform is not None:
+        orig_callback = attrs.get("callback")
+        def _wrapped_callback(ctx: t.Any, param: t.Any, value: t.Any) -> t.Any:
+            if orig_callback is not None:
+                value = orig_callback(ctx, param, value)
+            return transform(value)
+        attrs["callback"] = _wrapped_callback
+
     def decorator(f: FC) -> FC:
         _param_memo(f, cls(param_decls, **attrs))
         return f

warning: in the working copy of 'src/click/decorators.py', LF will be replaced by CRLF the next time Git touches it
EOF

git apply /tmp/solution.patch
