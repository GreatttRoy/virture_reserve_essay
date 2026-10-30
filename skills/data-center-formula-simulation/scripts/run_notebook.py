#!/usr/bin/env python3
"""Execute with an explicit kernel/cwd; verify Markdown before saving output."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('notebook',type=Path)
    parser.add_argument('--cwd',type=Path,required=True)
    parser.add_argument('--kernel',required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--report',type=Path)
    parser.add_argument('--timeout',type=int,default=600,help='每个代码单元超时秒数')
    args=parser.parse_args()
    if not args.cwd.is_dir() or args.timeout<=0:
        parser.error('cwd必须存在，timeout须为正')
    if args.report and args.report.resolve() in {args.notebook.resolve(),args.output.resolve()}:
        parser.error('report不得覆盖输入或输出笔记本')
    import nbformat
    from nbclient import NotebookClient
    notebook=nbformat.read(args.notebook,as_version=4)
    original_markdown=[c.source for c in notebook.cells if c.cell_type=='markdown']
    started=time.monotonic()
    report=dict(input=str(args.notebook.resolve()),output=str(args.output.resolve()),
                input_sha256=hashlib.sha256(args.notebook.read_bytes()).hexdigest(),
                kernel=args.kernel,executor_python=sys.executable,cwd=str(args.cwd.resolve()),
                model_validation_note='模型验收由笔记本内的项目计算检查执行；本脚本不把展示未达标自动认定为数学错误。')
    try:
        NotebookClient(notebook,timeout=args.timeout,kernel_name=args.kernel,
                       resources={'metadata':{'path':str(args.cwd.resolve())}}).execute()
        report['markdown_unchanged']=original_markdown==[c.source for c in notebook.cells if c.cell_type=='markdown']
        if not report['markdown_unchanged']:
            raise RuntimeError('Markdown原文发生变化，未写出执行结果')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        nbformat.write(notebook,args.output)
        report.update(completed=True,markdown_count=len(original_markdown),
                      code_cells=sum(c.cell_type=='code' for c in notebook.cells))
    except Exception as exc:
        report.update(completed=False,error_type=type(exc).__name__,error=str(exc))
    report['wall_seconds']=time.monotonic()-started
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report['completed'] else 1


if __name__=='__main__':
    raise SystemExit(main())
