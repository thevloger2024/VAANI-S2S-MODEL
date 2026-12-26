# MARK 38 Git Workflow — Push-first, safe history

The owner prefers **more verified pushes and fewer unnecessary pulls**. This does not mean bypassing remote changes or overwriting another contributor's work.

## Rules

- Use `main` as the default integration branch.
- Commit small, coherent, verified changes and push them regularly.
- Do not run `git pull` repeatedly as a routine ritual.
- Before editing or pushing, inspect the working tree and branch.
- If a push is rejected, fetch and inspect divergence before integration.
- Never use `git push --force` or `git push -f`.
- Do not discard local or remote changes to make a push succeed.
- Use a feature branch and consolidated PR when review is needed; avoid unnecessary PR fragmentation.
- Keep MARK 38 changes inside this repository.

## 1. First-time clone (recommended)

Clone the existing GitHub repository rather than initializing an unrelated local history:

```powershell
git clone https://github.com/thevloger2024/VAANI-S2S-MODEL.git
Set-Location .\VAANI-S2S-MODEL
git status --short --branch
git remote -v
```

## 2. Connect an existing local folder

Inspect first:

```powershell
git status --short --branch
git remote -v
git branch --show-current
```

Only when no `origin` remote exists:

```powershell
git remote add origin https://github.com/thevloger2024/VAANI-S2S-MODEL.git
```

Then set the branch and inspect before committing:

```powershell
git branch -M main
git status
git add -A
git diff --cached --stat
git commit -m "Describe the verified change"
git push -u origin main
```

**Important:** Use this sequence only when the local history is already based on this repository's history. If remote commits are absent locally, do not force-push. Clone the remote first or reconcile histories deliberately.

## 3. Normal incremental push (preferred routine)

```powershell
git status --short --branch
git add -A
git diff --cached --stat
git commit -m "Describe the verified change"
git push
```

Do not create an empty commit when there is nothing staged. Run project checks before committing and record the actual results.

## 4. When a push is rejected

Do not immediately retry and do not force-push. Inspect first:

```powershell
git status --short --branch
git fetch origin
git log --oneline --left-right HEAD...origin/main
git status
```

If the local branch is simply behind and the working tree is clean, a fast-forward-only update is appropriate:

```powershell
git pull --ff-only origin main
```

Then re-run relevant tests and push:

```powershell
git status --short --branch
git push
```

If both local and remote contain unique commits, stop and reconcile the actual changes deliberately. Do not blindly merge, rebase, reset, or discard files. Preserve both sides and document the resolution.

## 5. Pull policy

Pull only when remote commits must be integrated into the local working copy. Prefer checking with `git fetch origin` and inspecting the commit graph first. Use `git pull --ff-only origin main` when a safe fast-forward is possible. Avoid repeated pulls when local is already current.

## 6. Useful inspection commands

```powershell
git status --short --branch
git remote -v
git branch -vv
git log --oneline --decorate -12
git diff
git diff --cached
git fetch origin
git log --oneline --left-right HEAD...origin/main
```

## 7. Commands to avoid

Do not use these to get around a rejected push:

```powershell
git push --force
git push -f
git reset --hard
git clean -fd
```

They can overwrite remote history or destroy uncommitted work. Exceptional recovery must start with a backup and explicit review of affected commits and files.

## 8. Push checklist

Before push:
- Confirm repository is `thevloger2024/VAANI-S2S-MODEL`.
- Confirm intended branch and changed file list.
- Confirm unrelated MARK repositories are untouched.
- Run relevant tests/build/lint checks and record exact results.
- Commit only intended verified changes.
- Push without force and verify the remote commit.

After push:
- Record commit SHA, changed paths, checks, and date in the changelog/session record.
- Do not pull again unless new remote changes need integration.
