"""Reusable Streamlit UI fragments."""

from __future__ import annotations

import streamlit as st


def inject_css(css_text: str) -> None:
    st.markdown(css_text, unsafe_allow_html=True)


def hero(title: str, subtitle: str, badge: str | None = None) -> None:
    badge_html = f'<div class="pill">{badge}</div>' if badge else ""
    st.markdown(
        f"""
        <div class="hero">
            {badge_html}
            <h1>{title}</h1>
            <p style="font-size:1.05rem; max-width:800px;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(title: str, body: str | None = None) -> None:
    st.markdown(f'<div class="accent-header" style="font-size:1.25rem; margin:0.2rem 0 0.4rem 0;">{title}</div>', unsafe_allow_html=True)
    if body:
        st.markdown(f'<div class="subtle" style="margin-bottom:0.8rem;">{body}</div>', unsafe_allow_html=True)


def metric_card(label: str, value: str, caption: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="small-note">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def info_card(title: str, body: str, footer: str = "") -> None:
    st.markdown(
        f"""
        <div class="section-card">
            <div class="accent-header" style="font-size:1.05rem;">{title}</div>
            <p>{body}</p>
            <div class="small-note">{footer}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def helper_box(text: str) -> None:
    st.markdown(
        f"""
        <div class="section-card" style="padding:0.85rem 1rem; background:rgba(255,255,255,0.78);">
            <div class="small-note" style="font-size:0.9rem;">{text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def pills(items: list[str]) -> None:
    html = "".join(f'<span class="pill">{item}</span>' for item in items if item)
    st.markdown(html, unsafe_allow_html=True)
