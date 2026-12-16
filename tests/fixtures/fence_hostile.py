# tests/fixtures/fence_hostile.py
# -*- coding: utf-8 -*-
"""Testa robustez do _md_fence com crases no source."""
MARKDOWN_DOC = """
# exemplo
```python
def foo(): return 42
```

Texto depois.
"""

TRIPLE_INSIDE = """
Bloco inline: ``` no meio da string
"""

def _reproduce_fence():
    # linha com 3 crases sozinha:
    s = '```'
    return s


def _four_crases():
    s = '````'
    return s

# tests/fixtures/fence_hostile.py
# -*- coding: utf-8 -*-
"""Testa robustez do _md_fence com crases no source."""
MARKDOWN_DOC = """
# exemplo
```python
def foo(): return 42
```
...
