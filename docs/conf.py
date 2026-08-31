import os
import sys
import django


sys.path.insert(0, os.path.abspath(".."))

os.environ["DJANGO_SETTINGS_MODULE"] = "news_project.settings"

django.setup()


project = "News Application"
copyright = "2026, Kyra Daines"
author = "Kyra Daines"
release = "1.0"


extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
]


templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]


html_theme = "alabaster"

html_static_path = ["_static"]