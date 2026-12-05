# 988g7gsqhd 《北行日錄》知不足齋叢書刻本

| | |
|---|---|
| book-index 条目 | [`988g7gsqhd`](https://www.kaiyuanguji.com/book-index?id=988g7gsqhd)（book-index 里作 `Book/q/h/d/988g7gsqhd-北行日錄清乾隆道光間長塘鮑氏刊知不足齋叢書之一.json`） |
| 所属作品 Work | `d59f2hr8h0jm`《北行日錄》（宋 樓鑰 撰） |
| 所属丛编 | `8rlcsybg2hhl` 知不足齋叢書 |
| 底本 | 中國國家圖書館 地800/584（NLC bookid 312001066864，與《放翁家訓》合函），Wikimedia Commons 转存 `NLC403-312001066864-15647/15646`；`source/` 下两个 PDF 与 Commons 字节数一致 |
| 迁自 | `beixing-guben-workspace`（本机无远程的独立仓）`1ad5947` + 2026-09-20 当日未提交改动——**史在彼仓**，此处只有文件 |
| 册 id（引擎内） | `bxgb`（`books/bxgb.yaml`） |
| 控制台 URL 短 id | `beixing-guben`（`workspace.yaml`） |

樓鑰《北行日録》二卷，清乾隆知不足齋叢書刻本。**这里放这本书的数据，不放引擎代码**——
识别引擎在 [open-guji-cv](https://github.com/open-guji/open-guji-cv)。

本目录即引擎所认的 `GUJI_WORKSPACE`。路径勿手抄，从 id 取：
`export GUJI_WORKSPACE=$(python3 ../scripts/ws.py path 988g7gsqhd)`；
CLI 一律带 `-w`：`guji <cmd> bxgb -w $GUJI_WORKSPACE`。

## 这本书

| 项 | 值 |
|---|---|
| 版式 | **筒子頁**：一张扫描页 = 一整版 = 两个半叶，中间版心印「北行日録上／下」+ 叶次。**整版直接跑，不分页** |
| 几何 | 54 页全测：每半叶 9 列 + 版心 + 9 列 = 19 列位（版心第 10 列），列距中位 119px；每列 21 字，字格高 ≈70.6px；界行浅灰细线且 12.3% 槽位没印全 → Step1 走网格模式 |
| 管线 | `keben_body_v2` |
| 页序 | 1 = 書衣、2 = 內封、3–38 = 卷一、39–56 = 卷二（`pages: ["3-56"]`） |
| 证人 | 同书**现代排印本**的校對本（`corpus/beixingrilu_jiaoduiben.txt`，自 beixingrilu 工作区复制）。一行 ≠ 一列，只能走字流对齐；清刻本系统性改夷虜字眼，与校對本有版本学差异，是证据不是金标 |
| 版式特例 | 單行小注（小字只占列宽右半）78 格，Step3 1.11 起 `kind=jiazhu_solo`；雙行夹注 44 格 |

细节全在 `books/bxgb.yaml` 的注释里（版框搜索带、网格模式、二值输入、字体判定、字表…），
改配置改那里。

## 目录

| 路径 | 内容 | 体积 | git |
|---|---|---|---|
| `data_full/bxgb_scan/` | 原图 1–56.png，2801×2343 灰度，原生分辨率。2026-10-23 起在 R2 页表 `988g7gsqhd/01`（`guji source pull bxgb -w <本目录>`） | 154 MB | **不进** |
| `source/` | 国图/Commons 的两个 PDF，2026-10-23 起存 R2 `source/orig/988g7gsqhd/01/` | 7 MB | **不进** |
| `output/glyph.db` | 字形库索引（含 I.Ming 字体域），可由 store 重建 | 1 GB | **不进** |
| `output/glyph_store/` | **字形库真源**（刻例 PNG + JSONL，2026-09-25 起） | 23 MB | 进 |
| `output/human_verdicts_bxgb.json` | 人裁汇总 | 28 KB | 进 |
| `books/bxgb.yaml` | 册配置 | — | 进 |
| `corpus/` | 校對本 + 参考语料 | 72 KB | **不进**（2026-10-20 起在中心库（`guji db pull` 拉到数据目录），本仓已删） |
| `config/crop_exclusions.jsonl` `crop_exclusions_retired.jsonl` | 排除名单（只收非字与原刻残）及撤下来的 | — | 进 |
| `feedback/` | 事件日志、裁决表、点名清单（`lists/finished/` 是裁完归档的） | 3.5 MB | 进 |
| `review/batches/` | 审查批次与复核页（含 `exclusion_recheck_*`） | 0.7 MB | 进 |
| `reports/bxgb/` | 对勘 JSON、重跑日志 | 2.6 MB | JSON/log 不进 |
| `products/` `cache/` `binarized/` | 数值产物、列图/图块、二值副本，`guji pipeline` / `binarize` 重算 | 260 MB | 不进 |

## 字形库真源：`output/glyph_store/`（2026-09-25 起）

2026-09-25 首次导出 store（刻例 4,778 例 / 1,555 字形行），导出后 `rebuild` 到临时库逐表比对，
glyphs / instances / admissions / exemplars 四表逐行一致。此前 998 MB 的 `glyph.db` 是唯一真源、不进 git。

- 人裁或跑批后要**重新导出**：`glyph-db export`（导出只写刻例，I.Ming 字体域不导，
  换机器用 `glyph-db rebuild --store output/glyph_store` + `glyph-db import-font --edition font:iming` 还原）。
- cv 仓 `scripts/snapshot_glyph_store.py` 仍写死引擎仓路径，对本仓不可用（待修）。
- 旧仓 `D:\workspace\beixing-guben-workspace\output\` 里的 `.bak-*` 可以不再当备份依赖。

## 怎么用

```bash
cd /path/to/guji-workspace
export GUJI_WORKSPACE=$(python3 scripts/ws.py path 988g7gsqhd)
cd /path/to/open-guji-cv
guji status   bxgb --pages all -w $GUJI_WORKSPACE     # 各步新鲜度
guji progress bxgb -w $GUJI_WORKSPACE                 # Step9-9.0 待办看板
guji pipeline keben_body_v2 bxgb --from border_detect --pages all -w $GUJI_WORKSPACE
guji collate  bxgb -w $GUJI_WORKSPACE                 # 9.3 与校對本对勘
```

控制台：`GUJI_WORKSPACE=$GUJI_WORKSPACE guji console --port 8641 --no-browser`，
URL 里工作区段是 `beixing-guben`。

## 进度（2026-09-20 迁入时）

全书 54 页 Step1–7 全新鲜；文本字位 18,284 里 18,278 有字；Step7 待人裁 62（与定字裁决台
逐 id 相等）；对勘一致 17,674。挂着的事在 overview 仓
`项目进展/图片初步数字化/进度/Step9-结果整理/07、08` 与 `总览/12、13`。
