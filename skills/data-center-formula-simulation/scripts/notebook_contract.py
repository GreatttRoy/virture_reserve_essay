#!/usr/bin/env python3
"""Snapshot/check original Markdown or export its formula/text content; stdlib only."""
import argparse
import hashlib
import json
from pathlib import Path


def markdown_cells(path):
    document=json.loads(Path(path).read_text(encoding='utf-8'))
    return [(i,''.join(cell.get('source',[]))) for i,cell in enumerate(document['cells'])
            if cell.get('cell_type')=='markdown']


def snapshot(path):
    path=Path(path)
    cells=markdown_cells(path)
    return dict(schema_version=1,notebook=str(path.resolve()),
                notebook_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                markdown_cells=[dict(notebook_cell_index=i,source=s,
                    sha256=hashlib.sha256(s.encode()).hexdigest()) for i,s in cells])


def check(path, baseline):
    current=[s for _,s in markdown_cells(path)]
    old=[cell['source'] for cell in baseline['markdown_cells']]
    differences=[i for i in range(max(len(current),len(old)))
                 if i>=len(current) or i>=len(old) or current[i]!=old[i]]
    return dict(markdown_unchanged=not differences,original_markdown_count=len(old),
                current_markdown_count=len(current),changed_markdown_ordinals=differences)


def export_markdown(path):
    # 原文原样导出，不解析/改写公式，保留原始编号与附图链接。
    header=('# 原始公式与文字快照\n\n'
            f'来源：`{Path(path).name}`。本文件仅导出Markdown，未修订原式。'
            '附图链接沿用原文，若需渲染应同时提供源项目附件；执行勘误与补充假设须另文记录。\n')
    return header+'\n\n'.join(f'\n<!-- Original Markdown cell {i} -->\n\n{s}'
                              for i,s in markdown_cells(path))+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for name in ['snapshot','export','check']:
        child=sub.add_parser(name)
        child.add_argument('notebook',type=Path)
        if name=='check':
            child.add_argument('--snapshot',type=Path,required=True)
        else:
            child.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='check':
        result=check(args.notebook,json.loads(args.snapshot.read_text(encoding='utf-8')))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result['markdown_unchanged'] else 1
    if args.output.resolve()==args.notebook.resolve():
        parser.error('output不得覆盖输入笔记本')
    payload=(json.dumps(snapshot(args.notebook),ensure_ascii=False,indent=2)+'\n'
             if args.command=='snapshot' else export_markdown(args.notebook))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(payload,encoding='utf-8')
    print(args.output.resolve())
    return 0


if __name__=='__main__':
    raise SystemExit(main())
