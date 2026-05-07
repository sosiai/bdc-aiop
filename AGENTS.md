# BDC-AIOP

以根目录 `CLAUDE.md` 为唯一项目事实源。

- 新会话先读根目录 `CLAUDE.md`
- 进入 `frontend/` 或 `services/*/` 时，再读对应局部 `CLAUDE.md`
- `docs/` 目录仅按需读取，不默认展开
- 探索代码时优先使用 `code-review-graph`，仅在图信息不足时再读文件

如与其他说明冲突，以 `CLAUDE.md` 为准。
