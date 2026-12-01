# Profile picture proposal - Approved and implemented

The live users table already contains profile_photo. Current private account retrieval does not read it, and no upload endpoint, file validation or configured upload directory exists. No new database column is proposed.

The user's UI/UX request section 10.1 requires approval before implementing new picture storage configuration. The user explicitly approved this proposal on 2026-11-28 (Asia/Taipei). It is implemented in the local source and validated with isolated owners and temporary private storage; existing live users were not assigned pictures.

- Reuse users.profile_photo for an opaque, server-generated image key.
- Add a configurable private instance/profile_photos storage directory, outside public static files. Never accept client-supplied paths.
- Accept JPG/JPEG, PNG and WebP only. Limit the request and file size to 2 MB and decoded images to 16 megapixels; reject animated, malformed, truncated, disguised and unsupported images. Decode, resize and re-encode with Pillow to strip metadata and active content. Pillow is installed locally; declaring it as a runtime dependency would be included in the change.
- Add an authenticated, owner-only image response route and CSRF-protected upload action inside the existing Edit Profile form. Derive the owner from the signed-in session and enforce the existing session version.
- Show the saved picture/default avatar in Personal Information and preview a chosen file before upload. Preview alone never counts as persistence.
- Use temporary files and atomic replacement; commit the database reference only after a validated image exists. Clean up failed uploads and the previous owned image after a successful replacement.
- Preserve personal-field/password validation and notification feature state. No historical pictures or addresses will be invented.
- Test ownership, CSRF, content/size/dimension validation, traversal, failed writes, replacement and persistence using isolated fictional accounts and a temporary private directory before activation.

Affected files would include account_profile.py, modules.py, app.py storage configuration, requirements.txt, profile.html, profile.js and profile.css, plus a focused image helper and tests. No live schema migration is needed.

Rollback: restore the source backup and disable the new upload action; retain previously stored image keys/files until the owner approves cleanup. Never delete account records.

Approval status: **Approved by the user on 2026-11-28**. Implementation: completed. Validation: 91 server/security checks and 14 browser checks passed; source changes reuse the existing profile_photo column. Pillow 12.2.0 was already installed and is now declared in requirements.txt.
