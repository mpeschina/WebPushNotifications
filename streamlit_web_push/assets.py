from __future__ import annotations

import shutil
from importlib import resources
from pathlib import Path

import streamlit as st


def copy_static_assets(static_dir: str | Path = "static", *, overwrite: bool = False) -> list[Path]:
    target_dir = Path(static_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []

    asset_root = resources.files("streamlit_web_push") / "assets"
    for name in ("sw.js", "manifest.json", "icon-192.png", "icon-512.png"):
        target = target_dir / name
        if target.exists() and not overwrite:
            continue
        with resources.as_file(asset_root / name) as source:
            shutil.copyfile(source, target)
        copied.append(target)
    return copied


def configure_push_page(
    *,
    static_dir: str | Path = "static",
    overwrite_static: bool = False,
    app_title: str = "Streamlit Web Push",
    page_icon: str = ":material/notifications:",
) -> None:
    copy_static_assets(static_dir, overwrite=overwrite_static)
    st.set_page_config(page_title=app_title, page_icon=page_icon)
    st.markdown(
        """
        <link rel="manifest" href="./app/static/manifest.json">
        <meta name="theme-color" content="#ffffff">
        <meta name="apple-mobile-web-app-capable" content="yes">
        <meta name="apple-mobile-web-app-title" content="Streamlit Web Push">
        <link rel="apple-touch-icon" href="./app/static/icon-192.png">
        """,
        unsafe_allow_html=True,
    )
