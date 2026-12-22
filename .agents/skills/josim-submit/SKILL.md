---
name: josim-submit
description: On-demand JoSIM evidence delivery and archive verification only. No new physics or automatic external transfer.
---

# 按需交付

普通服务器执行在只追加登记和复核后停止，无需调用本技能。
完整打包仅适用于正式基线或正式合同、已授权对外交付、跨机迁移、长期不可变归档、
获准接口无法提供所需证据或用户明确要求导出。缺少授权不能靠导出绕过。
打包、Git 提交、外传、镜像和下载各按实际授权执行。禁止覆盖旧包或批改历史索引。
遵守合同 §XV，保留独立 PACKAGE_QA。不得调用求解器或做额外科学判断。

Before acting, read `memory/LUNA_EXECUTOR_MEMORY.md` and the active series'
README and local submit/package scripts. Inspect `git status`, HEAD/upstream, the
series scope, current QA, tag collisions, and the exact package/mirror targets.
Preserve unrelated changes; do not stage outside the requested series.

Prefer an existing series-local `scripts/submit.py` or `submit.sh` and follow
its established behavior. Do not bypass it with hand-written `git add`, ZIP,
checkpoint, or mirror logic. Use root `scripts/submit.py` only when the active
series has no local workflow; its generic special cases are not a universal
experiment convention.

Run the workflow's dry-run first and inspect its proposed files, package base,
head, package name, and push target. Submit/package must never call JoSIM or
trigger a follow-up solve. If the established workflow's QA fails, a base/hash
is ambiguous, a destination name collides, or unrelated source-authority
changes block submission, stop and report the exact blocker.

Keep experiment/source identity separate from package metadata identity. Bind a
package to the committed experiment HEAD specified by the local workflow; a
later checkpoint/QA metadata commit does not change that identity. Preserve old
packages, and refuse to overwrite same-name packages or mirrors. Verify mirror
bytes with SHA-256 where the workflow supports it, and describe exactly what
the workflow's QA did and did not verify. In particular, do not claim archive
CRC/member-hash QA merely because a detached package QA says `PASS`.

When complete, provide a concise executor summary (commits, package name/SHA,
mirror and push, QA, blockers) with scientific interpretation marked not
performed, then STOP.
