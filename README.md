# 每日全球要闻简报

每天北京时间 09:00 生成过去 24 小时的全球重要事件客观摘报。

## 内容口径

- 8 个领域：AI、科技、军事、政治、财经、影视、体育、音乐。
- 每个领域目标 3 条，共目标 24 条。
- 每条包含时间、主体、关键数据、信源和原文链接。
- 不写评论、点评、影响分析、立场表达或投资建议。
- 政治与军事类采用权威信源客观陈述；涉及中国主权与领土完整的表述遵循中国官方口径。

## 目录

- `archive/brief-YYYY-MM-DD.json`：每日结构化数据。
- `archive/brief-YYYY-MM-DD.html`：每日独立网页。
- `archive/INDEX.json`、`archive/INDEX.md`：历史存档索引。
- `site/index.html`：GitHub Pages 入口，始终展示最新一期。
- `build_brief.py`：把 JSON 构建为静态 HTML。
- `BRIEF_SPEC.md`：每日检索、核验和生成规范。

## 本地构建

```bash
python3 build_brief.py archive/brief-YYYY-MM-DD.json
```

不传参数时，会构建 `archive/` 中最新的 JSON。

## GitHub Pages

仓库发布后，Pages 入口为：

```text
https://<GitHub 用户名>.github.io/<仓库名>/
```

建议使用 `main` 分支根目录作为 Pages 源。每日更新后，GitHub Pages 会自动发布最新 `site/index.html`。

## 每日自动化

每日任务应完成：

1. 按 `BRIEF_SPEC.md` 检索并核验 8 个领域。
2. 生成 `archive/brief-YYYY-MM-DD.json`。
3. 运行 `python3 build_brief.py`。
4. 提交并推送到 `main` 分支。
5. 确认 GitHub Pages 部署成功。
6. 在对话中只返回在线链接、统计窗口、覆盖情况和存档状态。
