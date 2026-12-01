"""Append the notification-only style block once; preserve all unrelated header rules."""
from pathlib import Path
APP=Path(__file__).resolve().parents[4]
p=APP/"static/css/components/_header.css"
s=p.read_text(encoding="utf-8")
if "Persistent notification component" in s:raise RuntimeError("Already integrated")
s+="""
/* Persistent notification component only; surrounding header/profile layout unchanged. */
.notification-wrapper {
    --notification-blue: #0052CC;
    --notification-text: #1E293B;
    --notification-muted: #64748B;
    position: relative;
}
.notification-wrapper :is(.notification-menu, .notification-counter, .notification-state, .notification-load-more, .notification-operation-error, .notification-unread-dot)[hidden] { display: none; }
.notification-wrapper .notification-btn {
    position: relative;
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #FFFFFF;
    border-radius: 50%;
    background: #F7F8FB;
    color: #7180A0;
    font-size: 20px;
    box-shadow: 5px 5px 10px #94a3b838, -4px -4px 9px #fffffff2;
    cursor: pointer;
    transition: background-color 180ms ease, color 180ms ease, box-shadow 180ms ease;
}
.notification-wrapper .notification-btn:is(:hover, [aria-expanded=true]) {
    color: var(--notification-blue);
    background: #E8F0FF;
}
.notification-wrapper .notification-btn:active { box-shadow: inset 2px 2px 5px #94a3b833, inset -2px -2px 5px #fff; }
.notification-wrapper :is(button, a):focus-visible { outline: 3px solid var(--notification-blue); outline-offset: -3px; }
.notification-wrapper .notification-counter {
    position: absolute;
    top: -5px;
    right: -7px;
    min-width: 19px;
    height: 19px;
    padding: 0 4px;
    display: grid;
    place-items: center;
    background: #DC2626;
    color: #FFFFFF;
    border: 2px solid #F7F9FC;
    border-radius: 12px;
    font-size: 10px;
    font-weight: 700;
    line-height: 1;
    pointer-events: none;
}
.notification-wrapper .notification-menu {
    position: fixed;
    top: var(--notification-top, 76px);
    left: var(--notification-left, 12px);
    z-index: 1100;
    width: min(400px, calc(100vw - 24px));
    max-height: min(540px, var(--notification-height, calc(100vh - 100px)));
    display: flex;
    flex-direction: column;
    overflow: hidden;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    box-shadow: 8px 8px 24px #94a3b840, -4px -4px 14px #ffffffd9;
    color: var(--notification-text);
}
.notification-wrapper .notification-menu-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding: 14px 14px 10px;
}
.notification-wrapper .notification-menu-header h2 { margin: 0; font-size: 17px; line-height: 1.4; color: var(--notification-text); }
.notification-wrapper .notification-count { margin: 4px 0 0; color: var(--notification-muted); font-size: 12px; line-height: 1.5; }
.notification-wrapper .notification-mark-all {
    flex-shrink: 0;
    min-height: 36px;
    padding: 6px 4px;
    border: 0;
    border-radius: 8px;
    background: transparent;
    color: var(--notification-blue);
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
}
.notification-wrapper button:disabled { cursor: default; opacity: .6; }
.notification-wrapper .notification-filters { display: flex; gap: 8px; padding: 0 14px 12px; border-bottom: 1px solid #E2E8F0; }
.notification-wrapper .notification-filters button {
    min-height: 38px; padding: 8px 16px; border: 0; border-radius: 10px;
    color: var(--notification-text); background: #F4F6FA; font-size: 12px; cursor: pointer;
}
.notification-wrapper .notification-filters button[aria-pressed=true] { background: var(--notification-blue); color: #FFFFFF; }
.notification-wrapper .notification-scroll {
    min-height: 0;
    overflow-y: auto;
    overflow-x: hidden;
    max-height: 400px;
    overscroll-behavior: contain;
    scrollbar-width: thin;
    scrollbar-color: #CBD5E1 #FFFFFF;
}
.notification-wrapper .notification-scroll:focus-visible { outline: 2px solid var(--notification-blue); outline-offset: -2px; }
.notification-wrapper .notification-list { margin: 0; padding: 0; list-style: none; }
.notification-wrapper .notification-item { border-bottom: 1px solid #E2E8F0; }
.notification-wrapper .notification-item.is-read { background: #FFFFFF; }
.notification-wrapper .notification-item.is-unread { background: #F4F8FF; }
.notification-wrapper .notification-item-action {
    display: grid;
    grid-template-columns: 36px minmax(0, 1fr) 8px;
    gap: 10px;
    width: 100%;
    padding: 12px 14px;
    border: 0;
    background: transparent;
    color: var(--notification-text);
    text-align: left;
    cursor: pointer;
}
.notification-wrapper .notification-item-action:hover { box-shadow: inset 2px 2px 6px #94a3b81f, inset -2px -2px 6px #fff; }
.notification-wrapper .notification-icon {
    display: grid; place-items: center; width: 36px; height: 36px; border-radius: 10px;
    background: #E8F0FF; color: var(--notification-blue); font-size: 21px;
    box-shadow: 2px 2px 5px #94a3b81f, -2px -2px 5px #fff;
}
.notification-wrapper .notification-content { min-width: 0; }
.notification-wrapper :is(.notification-title, .notification-description, .notification-time, .notification-read-status) { display: block; overflow-wrap: anywhere; }
.notification-wrapper .notification-title { margin: 0 0 4px; font-size: 13px; line-height: 1.45; }
.notification-wrapper .notification-description { margin: 0 0 6px; font-size: 12px; line-height: 1.5; color: var(--notification-muted); }
.notification-wrapper .notification-time { color: var(--notification-muted); font-size: 11px; line-height: 1.5; }
.notification-wrapper .notification-read-status { margin-top: 3px; color: var(--notification-muted); font-size: 11px; }
.notification-wrapper .notification-unread-dot { width: 7px; height: 7px; margin-top: 6px; border-radius: 50%; background: var(--notification-blue); }
.notification-wrapper .notification-state { padding: 20px 14px; text-align: center; color: var(--notification-muted); }
.notification-wrapper .notification-state > i { display: block; margin-bottom: 8px; color: var(--notification-blue); font-size: 26px; }
.notification-wrapper .notification-state h3 { margin: 0; font-size: 13px; line-height: 1.5; color: var(--notification-text); }
.notification-wrapper .notification-state p { margin: 6px 0 0; font-size: 12px; line-height: 1.5; }
.notification-wrapper :is(.notification-retry, .notification-load-more) {
    display: inline-flex; align-items: center; justify-content: center;
    min-height: 40px; padding: 8px 14px; border: 1px solid #E2E8F0; border-radius: 9px;
    background: #FFFFFF; color: var(--notification-blue); font-size: 12px; font-weight: 600; cursor: pointer;
}
.notification-wrapper .notification-retry { margin-top: 10px; }
.notification-wrapper .notification-load-more { display: flex; margin: 10px auto; }
.notification-wrapper .notification-operation-error { margin: 0; padding: 8px 14px; color: #DC2626; font-size: 12px; line-height: 1.4; }
@media (prefers-reduced-motion: reduce) {
    .notification-wrapper .notification-btn { transition: none; }
}
"""
p.write_text(s,encoding="utf-8")
