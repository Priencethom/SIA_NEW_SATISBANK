# Sidebar CSS rollback

1. Keep any legitimate later sidebar edits before restoring.
2. Verify backup/_sidebar.css.original SHA-256 equals css_sha256 in integrity_baseline.json.
3. Restore only that backup's bytes to static/css/components/_sidebar.css in this project root.
4. Verify the restored checksum equals the original, reload the page (hard refresh if needed), and check original submenu/Help/Logout behavior.

No application restart or database rollback is needed for a static CSS restoration. Do not modify HTML, header styles, JavaScript, routes, datasets or database records. Retain this documentation and screenshots for review.
