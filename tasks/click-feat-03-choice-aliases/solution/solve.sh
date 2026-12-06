#!/usr/bin/env bash
set -euo pipefail

cd /workspace

cat << 'EOF' > /tmp/solution.patch
diff --git a/src/click/types.py b/src/click/types.py
index a70fd58..205627c 100644
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -243,9 +243,15 @@ class Choice(ParamType):
 
     name = "choice"
 
-    def __init__(self, choices: t.Sequence[str], case_sensitive: bool = True) -> None:
+    def __init__(
+        self,
+        choices: t.Sequence[str],
+        case_sensitive: bool = True,
+        aliases: t.Optional[t.Mapping[str, str]] = None,
+    ) -> None:
         self.choices = choices
         self.case_sensitive = case_sensitive
+        self.aliases = aliases
 
     def to_info_dict(self) -> t.Dict[str, t.Any]:
         info_dict = super().to_info_dict()
@@ -275,6 +281,10 @@ class Choice(ParamType):
         # `self.fail`
         normed_value = value
         normed_choices = {choice: choice for choice in self.choices}
+        if self.aliases is not None:
+            for alias, canonical in self.aliases.items():
+                if canonical in normed_choices:
+                    normed_choices[alias] = canonical
 
         if ctx is not None and ctx.token_normalize_func is not None:
             normed_value = ctx.token_normalize_func(value)

warning: in the working copy of 'src/click/types.py', LF will be replaced by CRLF the next time Git touches it
EOF

git apply /tmp/solution.patch
