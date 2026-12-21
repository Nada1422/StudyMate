# StudyMate: Registration and Sign In (Issue #21)

This feature overlay was prepared from the public StudyMate `main` source downloaded on 21 December 2026. It is intended for a separate `feature/authentication` branch, not a replacement repository. Existing business features (subjects, tasks, planner, analytics, notifications) are retained. The existing tracked `studymate.db` file is **not** included or modified.

## Apply the feature

1. Open the existing repository in VS Code or GitHub Codespaces. Check `git status` and save/commit your current work before switching branches. Run:

    ```bash
    git switch main
    git pull origin main
    git switch -c feature/authentication
    ```

    If that branch already exists, switch to it and review its existing work instead of creating another branch.
2. Extract this ZIP directly into the repository root. It includes the original file paths; accept replacements only for the listed files. If teammates have changed these files since the source snapshot, compare the changes first rather than overwrite their work.
3. Install the tested Python dependencies and run all tests:

    ```bash
    python -m pip install -r requirements.txt
    python -m pytest -q
    python -m streamlit run app.py
    ```

4. In the app, register a **test** account using a unique test email and a passphrase of at least 15 characters. Sign in. Add a test subject, sign out, create a second test account, sign in and confirm it cannot see the first account's data. Sign out and sign into the first account to confirm persistence.
5. Verify `git status --short` and `git diff`. Stage only the requested feature files (avoid account databases, `.venv`, passwords and private data):

    ```bash
    git add auth.py auth_ui.py app.py database.py subject_management.py requirements.txt .gitignore tests/test_auth.py tests/test_auth_ui.py .github/workflows/python-tests.yml README_AUTH.md
    git commit -m "Implement registration and sign-in with authentication tests"
    git push -u origin feature/authentication
    ```

6. Open a pull request from `feature/authentication` to `main`.

    **PR title:** Implement Registration and Sign In

    **PR description:**
    - Add email/password registration and authentication, validation, and sign-out.
    - Store salted password hashes and isolate account study data.
    - Protect all existing app pages from unauthenticated access.
    - Add authentication unit tests and Streamlit integration tests.
    - Update GitHub Actions to run the entire pytest suite.
    - Closes #21

7. Set Issue #21 to **In Progress** while implementing, then **In Review** when the PR is open. In GitHub Actions, wait for the Python Tests workflow result. Review failures, changes and conflicts; repeat testing after updates. Only merge to main after approval, tests and manual confirmation. Then mark the issue **Done**. The workflow is configured but has not been remotely executed by the assistant.

## Added or replaced files

| Path | Change |
| --- | --- |
| `auth.py` | Registration, login, salted PBKDF2-HMAC-SHA256 hashing, temporary per-account lockout, account-specific database path |
| `auth_ui.py` | Streamlit Sign In / Register forms and Sign Out |
| `app.py` | Authentication gate; all existing routes use the signed-in account's SQLite |
| `database.py` | Context-local database selection; fail closed if a Streamlit callback has no signed-in account scope |
| `subject_management.py` | Scope the independently rerunning deletion dialog to the signed-in account |
| `.gitignore` | Ignore local account/user data and database files |
| `requirements.txt` | Direct dependencies pinned to tested versions |
| `.github/workflows/python-tests.yml` | CI for main, feature and fix branch pushes, PRs and manual runs; use `python -m pytest -q` instead of unittest discovery alone |
| `tests/test_auth.py` | Auth, hash, duplicate email, invalid input, temporary lockout, SQL input, isolation, persistence and fail-closed tests |
| `tests/test_auth_ui.py` | Actual Streamlit AppTest tests: registration, invalid and valid login, page navigation, logout, cross-account isolation |

## Data isolation and limits

- Each account has a server-generated identifier. Passwords are salted and hashed; passwords are not stored in plaintext.
- Runtime accounts and per-user SQLite databases are in `.studymate_data/` by default; its location can be overridden with the `STUDYMATE_DATA_DIR` environment variable. The server must have a private persistent disk for deployed data. Do not commit it to Git.
- The tracked legacy `studymate.db` remains unchanged; its original shared data is intentionally NOT shown to new accounts. Decide separately if/how to migrate it to a particular account after making a backup. The application refuses unscoped database access from Streamlit rather than silently showing shared data. Existing CLI code/tests can use the legacy path.
- A session lasts for the current Streamlit browser connection; logout clears planner/widget session state. A reconnect may require a new login. There is no email ownership verification, password recovery, MFA, production-wide throttling or persistent login. This is suitable for an academic single-instance demo, not a complete public production identity service; for a production deployment use HTTPS, private durable storage, managed authentication and security review.
- The existing planner stores its own task list in session state; it is not yet a persisted per-user study planner. This patch clears it on logout, not changes its design.
- `.gitignore` does not untrack the existing tracked database file. Do not remove or publish it blindly; coordinate cleanup and backups with the team.
- No deployment is configured. GitHub Actions is CI (automated unit and integration tests), not CD to a hosting platform. Deployment can be added after final integration.

## References

- OWASP Password Storage Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- Streamlit AppTest API: https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest

## Remaining project integration work

- PR #18 (CSV export): use the authenticated database scope and manually verify download; review file layout before merging.
- PRs #15 and #16: inspect diffs for stale UI/CI/README changes, integrate useful changes only, run tests.
- Weekly analytics helpers are already present in analytics.py/charts.py, but the main Home route does not invoke the weekly chart yet. Connect that in its own reviewed change.
- Verify all five contributors' work, milestones, Scrum notes, test evidence, tracked database and environment cleanup. Run a final clean-install smoke test and full pytest suite on merged main.
