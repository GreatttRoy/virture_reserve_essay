# 需求侧响应返稿意见对应参考论文（下载归档）

本目录按 `download-institutional-papers` skill 的标准结构整理华南理工大学校园网内的合法下载结果。

## 口径

- 目标文献来自本目录内三份返修意见文档推荐参考文献的并集，去重后共 17 篇。
- 下载顺序：校园网直连 → 出版社/机构权限（IEEE Xplore、万方、CSEE 官网）→ 合法开放获取（arXiv、MDPI）。
- 只保留校验通过的 PDF（文件头 `%PDF-` 且可读取页数）；登录页、验证码页一律不落盘。
- 不写入任何账号、密码、Cookie、token 或临时签名 URL。

## 结果：17 / 17 全部拿到

| rank | 页数 | 文献 |
| --- | --- | --- |
| 1 | 10 | Provincial reserve capacity retention scheme for regional power grid (I): mechanism design |
| 2 | 12 | Contingency-Constrained Reserve Requirements in Joint Energy and Ancillary Services Auction |
| 3 | 13 | Incentivizing the Spatiotemporal Flexibility of Data Centers Toward Power System Coordination |
| 4 | 12 | Internet data centers participating in electricity network transition considering carbon-oriented demand response |
| 5 | 10 | Aggregation and Disaggregation of Energetic Flexibility from Distributed Energy Resources |
| 6 | 11 | A game-theoretic, market-based approach to extract flexibility from distributed energy resources |
| 7 | 12 | Design and practice of ancillary service market mechanism for power reserve in Shanxi Province |
| 8 | 10 | A Distributionally Robust Chance-Constrained Offering Strategy for Distributed Energy Resources in Joint Energy and Frequency Regulation Markets |
| 9 | 24 | Aggregation Method and Bidding Strategy for Virtual Power Plants in Energy and Frequency Regulation Markets Using Zonotopes |
| 10 | 21 | Integrating High-DER-Penetrated Distribution Systems into Energy Market with Feasible Region and Accompanying Strategic Bidding |
| 11 | 12 | Provincial reserve capacity retention scheme for regional power grid (II): optimization model |
| 12 | 9 | Aggregate Flexibility of Virtual Power Plants With Temporal Coupling Constraints |
| 13 | 10 | Offering Strategy of Wind-Power Producer: A Multi-Stage Risk-Constrained Approach |
| 14 | 9 | Linear Complementarity Models of Nash-Cournot Competition in Bilateral and POOLCO Power Markets |
| 15 | 19 | Aggregate Feasible Region of DERs: Exact Formulation and Approximate Models |
| 16 | 10 | AC-Feasible Power Transfer Regions of Virtual Power Plants: Characterization and Application |
| 17 | 6 | On Feasibility and Flexibility Operating Regions of Virtual Power Plants and TSO/DSO Interfaces |

## ScienceDirect 三篇（rank 4/6/8）的处理方式

ScienceDirect 用命令行 HTTP 打不通：直连会返回 HTML 或 Cloudflare 的 `Are you a robot?` 挑战页。
本次按“人工过一次验证 → 脚本自动接管”的方式完成：

1. `sciencedirect_manual_download.py` 打开文章页，检测到挑战页后打印提示并把 Safari 切到前台，然后保持轮询等待。
2. 用户手动完成一次验证。
3. 脚本检测到 `Brought to you by South China University of Technology` 后自动导出 PDF：rank 4（12 页）。
4. 同一次运行中 rank 6（11 页）、rank 8（10 页）**无需再次验证**直接下载成功。

该流程已固化到本地 skill：`download-institutional-papers/scripts/sciencedirect_manual_download.py`
与 `download-institutional-papers/references/sciencedirect_manual.md`。

## 与原始清单的偏差（已在 `papers.tsv` notes 标注）

- rank 2 原始清单标题无对应原文，改用最接近的 SCUC + 备用 + 输电约束文献（IEEE TPWRS 2009）。
- rank 13 原始清单仅给出泛称，取 Baringo & Conejo 同主题 IEEE TPWRS 原文。
- rank 15 原始清单标注作者为 Wang & Wu，实际原文作者为 Wen & Hu（IEEE TSG 2022）。
- rank 3/4/5/9/12 的作者与年份按 Crossref/OpenAlex 元数据校正。
- rank 16/17 使用 arXiv 合法预印本版本。

## 文件说明

- `papers.tsv`：统一文献清单（DOI、出版社、本地 PDF 路径）。
- `download_manifest.tsv`：下载状态清单。
- `pdfs/`：17 篇校验通过的 PDF。
- `metadata/`：Crossref/OpenAlex 元数据与免费版本检索结果。
- `logs/`：运行日志（不含敏感信息）。
- `scripts/`：本次使用的元数据解析与浏览器下载脚本。
