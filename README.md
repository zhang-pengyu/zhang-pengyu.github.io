# Pengyu Zhang · Academic Homepage

单页学术主页：照片在左、个人简介在右，随后为 News、Publications、Awards、Academic Activity、Resources。论文支持主题筛选及年份倒序；Resources 仅展示 VTUAV、EvSign、Tracking Survey。CV 链接直接打开 PDF，原 `/cv/` 地址保留跳转。

本人已于 2026-12-07 确认发布，正式地址为 https://pengyuzhang.me/ 。后续修改仍先本地预览，确认后再发布。

## 本地预览

在 Mac 上双击 `preview.command`，然后打开终端显示的地址：

http://127.0.0.1:8001/

也可以在此目录运行：

```sh
python3 scripts/preview.py
```

修改 `data/*.json` 并保存，刷新浏览器就会自动生成更新后的页面。关闭预览用 Ctrl+C。Python 3.9 或更新版本即可，无需安装额外依赖。

## 日常维护

详见 [MAINTENANCE.md](MAINTENANCE.md)。

| 内容 | 编辑文件 |
| --- | --- |
| 姓名、职位、简介、社交链接、照片、教育与经历、专利 | `data/profile.json` |
| News | `data/news.json` |
| 论文、作者、发表信息、分类、配图、资源链接 | `data/publications.json` |
| 分类按钮名称与顺序 | `data/topics.json` |
| Awards | `data/awards.json` |
| 学术活动、受邀报告、教学与编辑服务 | `data/activities.json` |
| 三项资源的介绍与链接 | `data/resources.json` |

`index.html`、`cv/index.html` 是生成文件；内容更新优先编辑 JSON。页面样式位于 `assets/site.css`，布局生成逻辑位于 `scripts/build.py`。

手动生成：

```sh
python3 scripts/build.py
```

这条命令只生成本地文件，不会上传、提交 Git 或发布网站。

## 页面设计与来源

布局参考 [Jon Barron](https://jonbarron.info/)，论文分类交互参考 [Richard Zhang](https://richzhang.github.io/)。当前实现为独立的静态 HTML / CSS / JS 与 Python 内容生成器；无需在服务器上运行 Python。详细来源见 [THIRD_PARTY.md](THIRD_PARTY.md)。

内容依据 2026-11-25 简历和旧主页。期刊年份按正式卷期年份记录。公开版不含生日、政治面貌、手机或微信等个人信息。

`data/profile.json` 中 `indexing` 当前为 true，允许搜索引擎收录；它只控制 robots 标记，不控制托管状态。发布需要将生成后的网站提交到仓库 main 分支；本地预览不会发布。
