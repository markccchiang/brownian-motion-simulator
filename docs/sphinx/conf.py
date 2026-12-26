"""Sphinx settings. Build from the project root with:

    uv run --group docs sphinx-build -W -b html docs/sphinx docs/sphinx/_build/html
"""

project = "Brownian motion simulator"
author = "Cheng-Chin Chiang"
copyright = "2026, Cheng-Chin Chiang"

extensions = ["myst_parser", "sphinx.ext.mathjax", "sphinx.ext.extlinks"]
myst_enable_extensions = ["dollarmath", "amsmath", "colon_fence"]
math_eqref_format = "Eq. ({number})"
exclude_patterns = ["_build"]

REPOSITORY = "https://github.com/markccchiang/brownian-motion-simulator/blob/master/"
extlinks = {"src": (REPOSITORY + "%s", "%s")}

html_theme = "furo"
html_title = project
