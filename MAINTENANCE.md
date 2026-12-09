# 主页维护说明

## 最常用的更新方式

1. 编辑对应的 `data/*.json` 内容文件。
2. 保存后刷新 http://127.0.0.1:8001/。如果预览没启动，双击 `preview.command`。
3. 检查桌面和手机布局、分类、作者顺序、年份及链接。
4. 确认后再单独发布。更新本地内容不会自动上线。

你也可以直接让 Codex 更新，例如：“新增这篇论文到 Video Perception，标为代表作，先给我本地预览。”

## 新增论文

把一条新记录加入 `data/publications.json` 的数组。复制相似记录后修改最方便：

```json
{
  "id": "your-paper-short-name",
  "title": "论文完整标题",
  "authors": "First Author, Pengyu Zhang, Other Author",
  "venue": "完整会议或期刊名称",
  "abbr": "CVPR",
  "year": 2027,
  "details": "页码或卷期信息，暂未确定可留空",
  "topics": ["segmentation"],
  "image": "assets/papers/your-paper.png",
  "summary": "用一句英文解释论文贡献；不需要时留空。",
  "summary_emphasis": [],
  "links": {
    "Paper": "https://example.org/paper",
    "Code": "https://github.com/example/project"
  }
}
```

- `id` 必须唯一，建议使用小写英文和短横线。
- `year` 使用数字，页面会自动按年份倒序组织；同一年内保留内容文件中的顺序。
- `topics` 支持多标签。同一篇论文可以写成 `["tracking", "events"]`，并出现在两个筛选结果中。
- 页面分为 Video Perception（`tracking`、`segmentation`）和 Bio-inspired Vision（`events`）两组。`robustness` 论文保留在 All 中。
- 图片放入 `assets/papers/`，`image` 填相对路径。没有图片时填空字符串 `""`，页面会用会议/期刊名称与年份占位，不会显示假论文图。
- 尚未发布的代码或网页链接直接省略对应字段，不要放 `#` 或不存在的地址。
- `details` 可保留卷期和页码作为资料，但主页与 CV 不显示；发表信息仅显示期刊／会议名称、缩写和年份。
- 姓名 `Pengyu Zhang` 会自动加粗。超过三位作者时，页面显示前三位加 et al.；完整名单仍保存在 JSON，悬停作者行可查看。桌面作者行保持单行，空间不足时使用省略号。
- 论文图片可点击放大；支持关闭按钮、Esc 和点击弹窗外部关闭，也可以打开原图。图片与右侧整块文字垂直居中。
- `summary_emphasis` 填写 summary 中需要红色加粗的原文短语，例如 `["arbitrary temporal scales"]`。每篇建议只强调 1–2 处，不要填写 HTML，也不使用 Selected work 标记。

## 修改主题分类

编辑 `data/topics.json`。每个分类有固定的 `id` 和展示用的 `label`：

```json
{"id": "tracking", "label": "Visual Tracking"}
```

大类通过 `children` 引用子类，例如 `{"id": "video-perception", "label": "Video Perception", "children": ["tracking", "segmentation"]}`。论文只需填写内部标签，会自动归入所属大类。页面显示 Video Perception 和 Bio-inspired Vision 两个方向，不显示子分类按钮；另有 Preprints 筛选。`hidden: true` 可以隐藏主题按钮，论文仍保留在 All 中。

修改 `label` 只改变按钮名称。修改 `id` 时，必须同时更新所有论文的 `topics` 和大类的 `children`；否则生成器会报错。按钮数量与论文计数自动生成；无论文的主题默认不会显示。All 自动存在。Preprints 使用 `show: true` 和 `show_empty: true`，即使为 0 篇也显示。后续添加 arXiv 论文时，在论文的 `topics` 中加入 `"preprints"`，可同时保留研究方向标签，例如 `["segmentation", "preprints"]`，数量会自动更新。

## 更新 News

每条 News 只对应一篇论文、一个活动或一项独立动态。不同论文和活动分别写成独立条目，各自填写月份与年份，并按时间倒序排列。

编辑 `data/news.json`，按照你希望展示的顺序排列，最新的放前面：

```json
{
  "date": "Feb 2027",
  "text": "Our paper ... was accepted to CVPR 2027.",
  "links": {"Project": "https://example.org/project"}
}
```

首页默认展示最近 12 个月（当前月份及之前 11 个月）的全部消息；若不足 5 条，则按时间倒序用更早消息补足 5 条（总数不足 5 条时全部展示）。Earlier news 仅保存剩余消息，与默认列表不重叠；没有剩余消息时自动隐藏。页面每次打开都会自动计算时间范围，无需手动搬移旧消息。系统按月份倒序排列；同月保留内容文件中的顺序。没有链接时使用 `"links": {}`。

## 修改简介和照片

编辑 `data/profile.json` 的 `bio` 段落、职位、单位、链接等。`bio` 用于照片右侧的经历介绍；`research` 用于下方通栏的研究方向，`collaboration` 紧随其后并与照片左边缘对齐；`links` 在页面中居中排列。照片路径由 `photo` 控制。替换为你授权公开的照片，建议使用 JPG / PNG / WebP。`updated` 填实际更新日期，格式为 `YYYY-MM-DD`。

公开版只放你希望公开的学术信息。CV 按钮直接打开 `assets/academic-cv-en.pdf`，原 `/cv/` 地址也会跳转到该 PDF。更新简历时替换此文件，再运行构建并发布；不要把它改回自动生成的 HTML 简历。

## Awards / Academic Activity / Resources

- `data/awards.json`：日期和获奖说明。
- `data/activities.json`：按 Workshop Organization、Invited Talks、Teaching、Editorial Service 分组。
- `data/resources.json`：当前仅保留 VTUAV Dataset、EvSign Dataset、Multimodal Tracking Survey。修改它们的介绍和链接即可。

## JSON 编辑注意事项

- 字符串使用英文双引号；两个条目之间有逗号，最后一项后不要再加逗号。
- 不要在 JSON 中写注释。
- 英文句子中的双引号需写成 `\"`；更简单的方式是用中文引号或避开引号。
- 遇到预览错误，页面会提示出错文件；修正并保存后刷新即可。

## 发布与回退

本人已于 2026-12-07 确认发布，正式地址为 https://pengyuzhang.me/ 。本地文件夹不会自动发布，也没有自动 push 或 deploy 脚本。

确认设计和内容后，可让 Codex 将这份静态网站更新到指定仓库，等待 Pages 部署并验证在线页面。正式发布前应确认域名，更新 `base_url`，并在希望搜索引擎收录时将 `indexing` 设为 true；该字段本身不会开启或关闭 GitHub Pages。

后续修改先本地审阅，确认后再提交到线上 main；该分支的提交会触发 Pages 更新。

每次正式发布保留一个 Git 提交；出现问题时可以回退。前一版源码还保存在远端 `backup/homepage-before-offline-2026-12-07` 分支。

## 导师链接和红色重点

`data/profile.json` 的 `bio_links` 将简介和 CV 中的对应姓名变成链接。例如：

```json
"bio_links": {
  "Prof. Li Cheng": "https://apps.ualberta.ca/directory/person/lcheng5"
}
```

`bio_emphasis` 中的原文短语会显示为红色。News、Awards 和活动条目同样支持 `emphasis`：

```json
{
  "date": "2026",
  "text": "SAM-I2V++ is published in IEEE TPAMI.",
  "emphasis": ["SAM-I2V++", "IEEE TPAMI"],
  "links": {"Code": "https://github.com/showlab/SAM-I2VPP"}
}
```

短语必须与 `text` 完全一致。不需要写 HTML。普通正文保持深色，链接保持蓝色，红色重点由 `assets/site.css` 的 `--red` 控制。

论文统一展示，不使用 Selected work 标记或代表作底色。只有在确有会议官方认定时，才另行标注 Oral / Highlight 等会议荣誉。
