/* Existing header notification component only. No synthetic records or unsafe HTML updates. */
(() => {
    "use strict";
    const root = document.getElementById("notificationWrapper");
    if (!root || root.dataset.notificationsReady) return;
    root.dataset.notificationsReady = "true";
    const bell = document.getElementById("notificationButton");
    const menu = document.getElementById("notificationMenu");
    const badge = root.querySelector("[data-notification-badge]");
    const summary = root.querySelector("[data-notification-count]");
    const list = root.querySelector("[data-notification-list]");
    const state = root.querySelector("[data-notification-state]");
    const more = root.querySelector("[data-notification-more]");
    const markAll = root.querySelector("[data-notification-mark-all]");
    const error = root.querySelector("[data-notification-action-error]");
    const scroll = root.querySelector("[data-notification-scroll]");
    const filters = [...root.querySelectorAll("[data-notification-filter]")];
    let filter = "all", cursor = null, sequence = 0, controller = null, mutation = false;
    function element(tag, className, text) {
        const node = document.createElement(tag);
        if (className) node.className = className;
        if (text !== undefined) node.textContent = text;
        return node;
    }
    function position() {
        if (menu.hidden) return;
        const rect = bell.getBoundingClientRect();
        const width = Math.min(400, window.innerWidth - 24);
        let top = rect.bottom + 12, available = window.innerHeight - top - 12;
        if (available < 200 && rect.top - 24 > available) {
            available = Math.min(520, rect.top - 24);
            top = rect.top - available - 12;
        }
        root.style.setProperty("--notification-left", Math.max(12, Math.min(rect.right - width, window.innerWidth - width - 12)) + "px");
        root.style.setProperty("--notification-top", Math.max(12, top) + "px");
        root.style.setProperty("--notification-height", Math.max(120, available) + "px");
    }
    function close(restore = false) {
        if (menu.hidden) return;
        menu.hidden = true;
        root.classList.remove("is-open");
        bell.setAttribute("aria-expanded", "false");
        bell.setAttribute("aria-label", "Open notifications");
        if (restore) bell.focus();
    }
    function setCount(value) {
        badge.hidden = value === 0;
        badge.textContent = value > 99 ? "99+" : String(value);
        summary.textContent = value === 0 ? "No unread notifications" : value + (value === 1 ? " unread notification" : " unread notifications");
        bell.setAttribute("aria-label", (menu.hidden ? "Open" : "Close") + " notifications" + (value ? ", " + value + " unread" : ""));
        markAll.disabled = value === 0 || mutation;
    }
    function showState(title, description, retry = false, login = false) {
        state.replaceChildren();
        state.hidden = false;
        const icon = element("i", "ri-notification-3-line");
        icon.setAttribute("aria-hidden", "true");
        state.append(icon, element("h3", "", title));
        if (description) state.append(element("p", "", description));
        if (retry) {
            const button = element("button", "notification-retry", "Retry");
            button.type = "button";
            button.addEventListener("click", () => load());
            state.append(button);
        }
        if (login) {
            const link = element("a", "notification-retry", "Sign in");
            link.href = root.dataset.notificationsLogin;
            state.append(link);
        }
    }
    function relative(iso) {
        const date = new Date(iso);
        if (!iso || Number.isNaN(date.getTime())) return ["Time unavailable", ""];
        const full = new Intl.DateTimeFormat("en-PH", {dateStyle: "medium", timeStyle: "long", timeZone: root.dataset.notificationsTimezone}).format(date);
        const minutes = Math.max(0, Math.floor((Date.now() - date.getTime()) / 60000));
        let text = minutes < 1 ? "Just now" : minutes < 60 ? minutes + (minutes === 1 ? " minute ago" : " minutes ago") :
            minutes < 1440 ? Math.floor(minutes / 60) + (Math.floor(minutes / 60) === 1 ? " hour ago" : " hours ago") :
            new Intl.DateTimeFormat("en-PH", {dateStyle: "medium", timeZone: root.dataset.notificationsTimezone}).format(date);
        return [text, full];
    }
    async function request(url, body, signal) {
        const response = await fetch(url, {method: body ? "POST" : "GET", credentials: "same-origin", cache: "no-store",
            headers: {Accept: "application/json"}, body: body ? new URLSearchParams({...body, csrf_token: root.dataset.notificationsToken}) : undefined, signal});
        if (!response.ok || !(response.headers.get("Content-Type") || "").includes("application/json")) throw new Error("Notification request unavailable");
        return response.json();
    }
    async function mutate(url, body) {
        if (mutation) return false;
        mutation = true;
        error.hidden = true;
        markAll.disabled = true;
        list.querySelectorAll("button").forEach(e => {e.disabled = true;});
        try {
            const result = await request(url, body);
            if (result.ok !== true || !Number.isSafeInteger(result.unread_count)) throw new Error("Invalid notification response");
            setCount(result.unread_count);
            return true;
        } catch {
            error.textContent = "Unable to update notifications. Please try again.";
            error.hidden = false;
            return false;
        } finally {
            mutation = false;
            list.querySelectorAll("button").forEach(e => {e.disabled = false;});
            markAll.disabled = badge.hidden;
        }
    }
    function item(record) {
        const row = element("li", "notification-item" + (record.is_read ? " is-read" : " is-unread"));
        row.dataset.notificationId = record.id;
        const button = element("button", "notification-item-action");
        button.type = "button";
        button.setAttribute("aria-label", record.title + (record.is_read ? ", read" : ", unread. Mark as read") + (record.url ? " and open related page" : ""));
        const iconBox = element("span", "notification-icon");
        const icon = element("i", /^ri-[a-z0-9-]+$/.test(record.icon) ? record.icon : "ri-notification-3-line");
        icon.setAttribute("aria-hidden", "true");
        iconBox.append(icon);
        const content = element("span", "notification-content");
        const title = element("strong", "notification-title", record.title);
        const description = element("span", "notification-description", record.message);
        const time = element("time", "notification-time");
        const [shortTime, fullTime] = relative(record.created_at);
        if (fullTime) time.dateTime = record.created_at;
        time.textContent = shortTime;
        if (fullTime) {time.title = fullTime; time.setAttribute("aria-label", fullTime);}
        const status = element("span", "notification-read-status", record.is_read ? "Read" : "Unread");
        content.append(title, description, time, status);
        const dot = element("span", "notification-unread-dot");
        dot.setAttribute("aria-hidden", "true");
        dot.hidden = record.is_read;
        button.append(iconBox, content, dot);
        button.addEventListener("click", async () => {
            if (!await mutate(root.dataset.notificationsRead, {notification_id: record.id})) return;
            if (record.url) {
                const target = new URL(record.url, location.origin);
                if (target.origin === location.origin && record.url.startsWith("/") && !record.url.startsWith("//")) {
                    location.assign(target.href);
                    return;
                }
            }
            await load();
        });
        row.append(button);
        return row;
    }
    async function load(append = false) {
        if (root.dataset.notificationsAuthenticated !== "true") {
            summary.textContent = "Sign in to view notifications";
            badge.hidden = true; markAll.disabled = true; more.hidden = true;
            list.replaceChildren();
            showState("Sign in to view notifications", "Account updates belong to your signed-in account.", false, true);
            return;
        }
        controller?.abort();
        controller = new AbortController();
        const serial = ++sequence, oldCursor = cursor;
        error.hidden = true;
        if (!append) {list.replaceChildren(); cursor = null; scroll.scrollTop = 0;}
        more.hidden = true;
        showState("Loading notifications…", "");
        list.setAttribute("aria-busy", "true");
        const url = new URL(root.dataset.notificationsList, location.origin);
        url.searchParams.set("filter", filter);
        if (append && oldCursor) url.searchParams.set("before", oldCursor);
        try {
            const data = await request(url.href, undefined, controller.signal);
            if (serial !== sequence) return;
            if (!Array.isArray(data.items) || !Number.isSafeInteger(data.unread_count) || data.unread_count < 0) throw new Error("Invalid notification response");
            if (!append) list.replaceChildren();
            const existing = new Set([...list.children].map(e => e.dataset.notificationId));
            data.items.forEach(record => {if (!existing.has(record.id)) list.append(item(record));});
            cursor = data.next_cursor;
            setCount(data.unread_count);
            more.hidden = !cursor;
            state.hidden = list.children.length > 0;
            if (!list.children.length) showState(filter === "unread" ? "You're all caught up!" : "No notifications yet",
                filter === "unread" ? "You have no unread notifications." : "Your account and banking updates will appear here.");
        } catch (failure) {
            if (failure.name === "AbortError" || serial !== sequence) return;
            if (append) cursor = oldCursor;
            badge.hidden = true; markAll.disabled = true;
            summary.textContent = "Unread count unavailable";
            showState("Unable to load notifications. Please try again.", "", true);
        } finally {
            if (serial === sequence) list.removeAttribute("aria-busy");
            position();
        }
    }
    bell.addEventListener("click", event => {
        if (!menu.hidden) {close(); return;}
        menu.hidden = false;
        root.classList.add("is-open");
        bell.setAttribute("aria-expanded", "true");
        bell.setAttribute("aria-label", "Close notifications");
        position();
        load();
        if (event.detail === 0) filters.find(e => e.getAttribute("aria-pressed") === "true")?.focus();
    });
    document.addEventListener("keydown", event => {
        if (event.key === "Escape" && !menu.hidden) {event.preventDefault(); close(true);}
    });
    document.addEventListener("click", event => {if (!root.contains(event.target)) close();});
    window.addEventListener("resize", position);
    window.addEventListener("scroll", position, true);
    filters.forEach(button => button.addEventListener("click", () => {
        filter = button.dataset.notificationFilter;
        filters.forEach(e => e.setAttribute("aria-pressed", String(e === button)));
        load();
    }));
    markAll.addEventListener("click", async () => {
        if (await mutate(root.dataset.notificationsReadAll, {})) await load();
    });
    more.addEventListener("click", () => load(true));
    load();
})();
