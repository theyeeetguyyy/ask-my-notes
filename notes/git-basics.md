---
tags: [dev, vcs]
---
# Git basics

The everyday loop is `git add`, `git commit`, `git push`. Check what changed with `git status` and `git diff` before committing.

## Undoing things

To undo the last commit but keep your changes in the working tree, run `git reset --soft HEAD~1`. Use `git reset --hard HEAD~1` only if you really want to throw the changes away.

If the commit is already pushed, do not rewrite history. Use `git revert <sha>` instead, which creates a new commit that reverses the old one.

To discard edits to a single file that have not been committed, use `git restore <file>`.

## Branching

Create and switch to a branch with `git switch -c feature-name`. Merge it back with `git merge`, or rebase onto main first if you want a linear history. Delete merged branches with `git branch -d`.
