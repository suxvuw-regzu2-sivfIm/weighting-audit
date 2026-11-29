"""CLI entrypoint for a transparent, model-agnostic evaluation audit."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
import pandas as pd
from .core import audit


def main(argv=None):
    p=argparse.ArgumentParser(prog='weighting-audit',description='Compare capacity history vs no history under record- and cell-weighted MAE.')
    p.add_argument('csv',help='One row per paired held-out test record (CSV).')
    p.add_argument('--version', action='version', version='weighting-audit 0.1.2')
    p.add_argument('--cell',default='cell');p.add_argument('--truth',default='q_Ah')
    p.add_argument('--baseline',default='baseline_Ah');p.add_argument('--history',default='history_Ah')
    p.add_argument('--record',default='record_key',help='Unique record ID; use --record none only if IDs are truly unavailable')
    p.add_argument('--truth-unit',default='Ah',choices=('Ah','mAh','uAh'))
    p.add_argument('--baseline-unit',default='Ah',choices=('Ah','mAh','uAh'))
    p.add_argument('--history-unit',default='Ah',choices=('Ah','mAh','uAh'))
    p.add_argument('--missing',default='error',choices=('error','drop'))
    p.add_argument('--out',default='audit_output',help='Destination directory for summary.json, per_cell.csv, record_counts.csv')
    a=p.parse_args(argv)
    try:
        df=pd.read_csv(a.csv)
        result=audit(df,cell_col=a.cell,true_col=a.truth,baseline_col=a.baseline,
                     history_col=a.history,record_col=None if a.record.lower()=='none' else a.record,
                     true_unit=a.truth_unit,baseline_unit=a.baseline_unit,history_unit=a.history_unit,missing=a.missing)
        dest=Path(a.out);dest.mkdir(parents=True,exist_ok=True)
        (dest/'summary.json').write_text(json.dumps(result.summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        result.per_cell.to_csv(dest/'per_cell.csv',index=False)
        result.per_cell[['n_records']].value_counts().rename('n_cells').reset_index().sort_values('n_records').to_csv(dest/'record_counts.csv',index=False)
        s=result.summary
        print(f"Rows={s['n_records']}; cells={s['n_cells']}; dropped={s['dropped_records']}")
        print(f"Record MAE: {s['record_MAE_baseline_mAh']:.4f} -> {s['record_MAE_history_mAh']:.4f} mAh; delta={s['record_delta_mAh']:+.4f}")
        print(f"Cell MAE:   {s['cell_MAE_baseline_mAh']:.4f} -> {s['cell_MAE_history_mAh']:.4f} mAh; delta={s['cell_delta_mAh']:+.4f}")
        print('SIGN REVERSAL' if s['sign_reversal'] else 'No sign reversal')
        print(f"Outputs: {dest.resolve()}")
    except (ValueError, KeyError, AssertionError, OSError, pd.errors.ParserError) as exc:
        print('Audit failed:',exc,file=sys.stderr);return 2
    return 0
if __name__=='__main__':
    raise SystemExit(main())
