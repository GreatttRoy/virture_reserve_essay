"""Build reviewable terminology and connector proposals from actual source hits.

Local English occurrence is evidence of usage, not proof of a bilingual mapping.
No source text or translation ledger is changed by this script.
"""
from pathlib import Path
import collections
import json
import re

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "1104MDPI_template_ACS/translation"


def read_rows(name):
    return [line.split("|") for line in (BASE / name).read_text().splitlines()
            if line.strip() and not line.startswith("#")]


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def main():
    approval_path = BASE / "terminology_approval.json"
    approval = json.loads(approval_path.read_text()) if approval_path.exists() else {}
    approved = approval.get("status") == "approved"
    paragraphs = json.loads((BASE / "source/paragraphs.json").read_text())
    body = [p for p in paragraphs if p["chapter"] != "references"]
    corpus_paths = sorted(p for p in (ROOT / "翻译 - 副本/db").rglob("*")
                          if p.suffix in {".md", ".bib", ".json", ".yaml", ".yml", ".txt"})
    corpus = []
    for path in corpus_paths:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        corpus.append((path, text, text.lower()))
    save(BASE / "source/reference_corpus_inventory.json", [
        {"path": str(p.relative_to(ROOT)), "bytes": p.stat().st_size} for p in corpus_paths])
    terms, absent = [], []
    for category, zh, en, alt, note in read_rows("term_candidates.txt"):
        override = approval.get("overrides", {}).get(zh, {})
        en = override.get("en_preferred", en)
        alt = override.get("en_alternatives", alt)
        note = override.get("note", note)
        locations = [p["id"] for p in body if zh in p["text"]]
        # An approved target term can legitimately have no literal source occurrence.
        if not locations and category != "已确认":
            absent.append(zh)
            continue
        phrase = re.sub(r"\s*\([A-Za-z–—-]+\)$", "", en)
        evidence = []
        for path, text, low in corpus:
            start = low.find(phrase.lower())
            while start >= 0:
                end = start + len(phrase)
                if (start == 0 or low[start-1] not in "abcdefghijklmnopqrstuvwxyz") and (
                        end == len(low) or low[end] not in "abcdefghijklmnopqrstuvwxyz"):
                    break
                start = low.find(phrase.lower(), start + 1)
            if start >= 0:
                evidence.append({"path": str(path.relative_to(ROOT)),
                                 "line": text.count("\n", 0, start) + 1,
                                 "excerpt": re.sub(r"\s+", " ", text[max(0, start-60):start+len(phrase)+100])})
                if len(evidence) == 2:
                    break
        origin = "用户已确认" if category == "已确认" else (
            "原稿显式英文" if zh in {"跨区域虚拟备用联合体", "自动发电控制", "Aumann–Shapley"}
            else "模型建议（有本地英文用例）" if evidence else "模型推断")
        terms.append({"id": f"TERM-{len(terms)+1:03}", "category": category,
                      "zh": zh, "en_preferred": en, "en_alternatives": alt,
                      "source_locations": locations, "origin": origin, "local_english_evidence": evidence,
                      "note": note, "status": "approved" if approved or category == "已确认" else "proposed"})
    connectors = []
    for zh, en, alt, context in read_rows("connector_candidates.txt"):
        locations = [p["id"] for p in body if zh in p["text"] and p["role"] == "prose"]
        if locations:
            connectors.append({"zh": zh, "recommended": en, "alternatives": alt,
                               "context": context, "source_locations": locations,
                               "note": "按连接语义使用；字符串命中不代表每次均为连接词"})
    save(BASE / "terminology.json", terms)
    save(BASE / "connectors.json", connectors)
    counts = collections.Counter(t["origin"] for t in terms)
    hit_count = sum(bool(t["local_english_evidence"]) for t in terms)
    model_count = sum(t["origin"].startswith("模型") for t in terms)
    metrics = {"terms": len(terms), "connectors": len(connectors),
               "origin_counts": dict(counts), "model_suggested_count": model_count,
               "model_suggested_percent": round(model_count/len(terms)*100, 2),
               "local_english_usage_hits": hit_count,
               "local_english_usage_hit_percent": round(hit_count/len(terms)*100, 2),
               "db_confirmed_bilingual_mapping_count": 0,
               "corpus_text_files_scanned": len(corpus_paths),
               "excluded_candidates_absent_from_source": absent}
    save(BASE / "review/terminology_metrics.json", metrics)
    md = ["# 翻译对应表", "", "> 2026-11-04 · " + ("门禁2已通过；按用户修改锁定译法" if approved else "门禁2审阅稿 · 正文尚未翻译"), "",
          "唯一正文来源：`refs/【1104】energies 论文_中文初稿_图表公式编号修订版.docx`。定位编号见 `source/中文原文索引.md`。",
          "",
          f"术语 {len(terms)} 项；承接词 {len(connectors)} 项；已扫描本地参考文本 {len(corpus_paths)} 个。",
          f"模型建议/推断 {model_count}/{len(terms)}（{metrics['model_suggested_percent']}%）；本地英文用例命中 {hit_count}/{len(terms)}（{metrics['local_english_usage_hit_percent']}%）。",
          "",
          "本地英文用例仅证明表达在现有资料中出现，不表示已证实中英逐项对应。严格的已核验 db 双语映射计数为0；本表未将英文字符串命中冒充权威译法。原稿显式英文及用户确认另列。",
          "",
          "规则：首选词形随句法调整单复数和大小写；缩写首次展开。承接词按原句逻辑选择，不增加论断，不拆句或并句。备选仅供此次审阅比较；专业术语通过后固定首选。",
          "", "## 一、专业术语中英对照", ""]
    last = None
    for term in terms:
        if term["category"] != last:
            last = term["category"]
            md += [f"### {last}", "", "| 编号 | 中文 | 英文首选 | 备选 | 依据与首处 | 说明 |",
                   "|---|---|---|---|---|---|"]
        loc = term["source_locations"][0] if term["source_locations"] else "目标规范词"
        evidence = term["origin"] + "；" + loc
        if term["local_english_evidence"]:
            hit = term["local_english_evidence"][0]
            evidence += f"；[用例](<{(ROOT / hit['path']).as_posix()}:{hit['line']}>)"
        md.append("| " + " | ".join(cell(x) for x in [term["id"], term["zh"], term["en_preferred"],
                                                     term["en_alternatives"], evidence, term["note"]]) + " |")
        # Blank lines between categories are inserted when reading the next heading.
        if term is not terms[-1] and terms[terms.index(term)+1]["category"] != last:
            md.append("")
    md += ["", "## 二、承接词中英对照", "", "| 中文 | 推荐 | 备选 | 语义与使用场景 | 首处 |",
           "|---|---|---|---|---|"]
    for c in connectors:
        md.append("| " + " | ".join(cell(x) for x in [c["zh"], c["recommended"], c["alternatives"],
                                                     c["context"], c["source_locations"][0]]) + " |")
    md += ["", "## 三、归并与语义决策", "",
           "以下归并暂未执行；回复时可逐项修改。已确认的四项规范保持有效。", "",
           "| 项目 | 原文位置和表达 | 建议 | 待确认原因 |", "|---|---|---|---|",
           "| Q1 出清成本的其他变体 | P0272/P0279：联合调度成本；P0242/P0304：系统出清成本；P0310：全系统出清成本；T12：出清成本合计 | 在这些描述联合电能量与备用目标的语境统一为联合出清成本 / joint clearing cost | 超出已指定的系统调度成本这一字面变体 |",
           "| Q2 产品称谓 | P0068/P0071/P0078：虚拟负荷备用；其他多处：虚拟备用 | 若均指本文同一产品，统一为虚拟备用 / virtual reserve | 需要确认两者不是上下位概念 |",
           "| Q3 利润名称 | P0298：净利润；P0304/P0313/P0330：净收益；图16题注：总利润 | 对同一 DCO 扣减公式下的指标统一为净利润 / net profit；其他收益保持原义 | 需避免把总收入与净利润误合并 |",
           "| Q4 需求响应 | P0006/P0250：需求响应；P0244/P0252：需求侧响应 | 统一为需求响应 / demand response | 中文存在两种称谓 |",
           "| Q5 任务转移与任务迁移 | P0017/P0019：任务转移；P0029及模型：任务迁移 | 暂不统一；引用文献按原文语义译 task transfer，本模型用 task migration | 文献中的任务分配或负荷转移不一定发生已到达任务迁移 |",
           "| Q6 新能源与可再生能源 | P0005：新能源；P0002/P0154：可再生能源 | 在明确指风电、光伏的句子中译 renewable energy，但不统一改写中文索引 | 需要确认是否保留术语差异 |",
           "| Q7 预测偏差与预测误差 | P0094：预测误差；P0185/P0287：预测偏差 | 暂按 forecast error / forecast deviation 分别翻译 | 不直接合并任务到达误差与风电偏差 |",
           "| Q8 收益分配与收益分摊 | P0133：收益分摊；P0019/P0024：收益分配 | 同一收入分配机制可统一为收益分配 / revenue allocation；成本分摊单独保留 | 原文 A–S 成本分摊和收入分配应区分 |",
           "| Q9 成本核算边界 | P0088：备用机组成本是 CRVRC 向机组购买服务的支付；P0154：联合出清成本按申报报价计算；P0020：系统采购成本、备用采购成本 | 仅按已确认清单统一备用成本/备用采购费用；备用机组成本和其余采购成本先保留，逐处核对 | 支付费用、报价目标值和资源成本不必相等 |",
           "| Q10 智算任务 | P0071：可中断智算任务；P0256：典型智算任务 | 暂译 AI computing task；其他计算任务仍译 computational task | 原文例示还含科学计算和数据处理，不能扩大为全部 AI 负载 |",
           "| Q11 负荷备用 | P0167/P0173/P0180：负荷备用 | 暂译 load reserve 并保留方向；如原意仅为 upward/downward reserve，请确认统一范围 | 防止改变备用产品边界 |",
           "", "## 四、待确认译法清单与来源", "",
           "除类别“已确认”的4项外，本表所有条目均为待确认建议。上表逐条标注来源；未核验 db 双语映射的表达均不能视为已获权威译法。完整命中位置、英文用例片段见 `terminology.json`。",
           "", "## 五、门禁2回复", "",
           "请回复 `判定: YES` 或 `判定: NO`，附修改意见。可写“YES，采用Q1—Q11建议”，或逐项改动。独立题名及关键词缺失，见 `review/待确认问题.md`；确认术语不表示授权补写缺失内容。", ""]
    rendered = "\n".join(md)
    if approved:
        rendered = rendered[:rendered.index("## 三、归并与语义决策")]
        rendered += "## 三、已确认归并与语义决策\n\n"
        rendered += "原审阅稿保存在 `review/gate2_submitted/`；以下为本轮用户确认。\n\n"
        rendered += "| 项目 | 决策 |\n|---|---|\n"
        rendered += "\n".join(f"| {key} | {value} |" for key, value in approval["decisions"].items())
        rendered += "\n\n## 四、执行约束\n\n所有166项术语及34项承接词已获确认，用户指定译法覆盖原候选。中标容量使用 awarded capacity；中标若在能量语境中，保留原量纲，不把能量改为容量。任务迁移、联合报价分别固定 task migration、joint bidding。\n\n"
        rendered += "原文索引保持不变；统一用语仅用于译文、规范中文对照及后续图表。采购成本、支付费用与报价目标成本按Q9区分。后续发现新术语或新的归并需求仍须咨询。\n\n"
        if (BASE / "frontmatter.json").exists():
            rendered += "题名和关键词已按用户随后提供的英文填入模板，见 frontmatter.json；关键词 joint pricing 保留用户原文，正文联合报价仍用 joint bidding。"
        else:
            rendered += "题名和关键词未在指定Word中提供，暂缺，不补写。"
        rendered += "原稿符号和数据问题随对应章节审阅，不以术语确认代替模型修订授权。\n"
    (BASE / "翻译对应表.md").write_text(rendered, encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
