"""Read-only checks of the saved handoff; never fit or select forecasting models."""
from pathlib import Path
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def verify_hashes():
    hashes = json.loads((ROOT/'reports/test/reproduction_hashes.json').read_text())
    for name, expected in hashes.items():
        path = ROOT / name.replace('\\', '/')
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
    manifest = json.loads((ROOT/'reports/download_manifest.json').read_text())
    for item in manifest['files']:
        path = ROOT/item['path'].replace('\\', '/')
        # Git checkouts intentionally omit raw inputs; the submission ZIP includes them.
        if path.exists():
            assert hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], path


def verify_forecasts():
    summary = pd.read_csv(ROOT/'reports/test/test_metrics.csv')
    reference = None
    for model, rows in summary.groupby('model'):
        frame = pd.read_csv(ROOT/f'reports/test/{model}.csv', parse_dates=['origin','target'])
        keys = frame[['origin','target','horizon','actual']]
        if reference is None:
            reference = keys
        else:
            pd.testing.assert_frame_equal(reference, keys)
        assert frame.groupby('horizon').size().to_dict() == {1:366,7:360}
        assert ((frame.target-frame.origin).dt.days == frame.horizon).all()
        for row in rows.itertuples():
            g = frame[frame.horizon.eq(row.horizon)]
            err = g.prediction-g.actual
            np.testing.assert_allclose([np.sqrt(np.mean(err**2)),np.abs(err).mean()],
                                       [row.rmse,row.mae],rtol=1e-12)
            if model != 'persistence':
                np.testing.assert_allclose([
                    ((g.actual>=g.lower)&(g.actual<=g.upper)).mean(),
                    (g.upper-g.lower).mean()], [row.coverage,row.mean_width],rtol=1e-12)


def verify_notebook():
    notebook = json.loads((ROOT/'notebooks/temperature_forecasting_demo.ipynb').read_text(encoding='utf-8'))
    cells = [c for c in notebook['cells'] if c['cell_type']=='code']
    assert len(cells)==5
    assert [c['execution_count'] for c in cells]==list(range(1,6))
    assert not any(o['output_type']=='error' for c in cells for o in c['outputs'])


def verify_gp_extension():
    folder = ROOT/'reports/gp'
    if not (folder/'test_metrics.csv').exists():
        return
    protocol = json.loads((folder/'protocol.json').read_text())
    for name, expected in protocol['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    assert hashlib.sha256((ROOT/'data/processed/72785794129_daily.csv').read_bytes()).hexdigest() == protocol['data_sha256']
    hashes = json.loads((folder/'reproduction_hashes.json').read_text())
    for name, expected in hashes.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    summary = pd.read_csv(folder/'test_metrics.csv')
    baseline = pd.read_csv(ROOT/'reports/test/combined_K3_101.csv')
    for model, scores in summary.groupby('model'):
        forecasts = pd.read_csv(folder/f'{model}_test.csv')
        pd.testing.assert_frame_equal(forecasts[['origin','target','horizon','actual']],
                                      baseline[['origin','target','horizon','actual']])
        for row in scores.itertuples():
            g = forecasts[forecasts.horizon.eq(row.horizon)]
            error = g.prediction-g.actual
            np.testing.assert_allclose(np.sqrt(np.mean(error**2)), row.rmse, rtol=1e-12)
    notebook = json.loads((ROOT/'notebooks/temperature_forecasting_demo.ipynb').read_text(encoding='utf-8'))
    cells = [c for c in notebook['cells'] if c['cell_type']=='code']
    assert len(cells)==5 and [c['execution_count'] for c in cells]==list(range(1,6))
    assert not any(o['output_type']=='error' for c in cells for o in c['outputs'])


def verify_current_documents():
    receipt=json.loads((ROOT/'reports/final/document_verification.json').read_text())
    assert (receipt['main_text_pages'],receipt['references_start_page'],receipt['total_paper_pages'])==(9,10,10)
    assert receipt['authors']==['Laman Mirzayeva','Jiayu Tian']
    for name,digest in receipt['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for folder,output in [('paper','output/pdf'),('presentation','output/presentation')]:
        for source in (ROOT/folder).glob('CPTS570_GP_Temperature_Forecasting.*'):
            assert source.read_bytes()==(ROOT/output/source.name).read_bytes(),source
    with zipfile.ZipFile(ROOT/'presentation/CPTS570_GP_Temperature_Forecasting.pptx') as archive:
        assert archive.testzip() is None
        slides=[n for n in archive.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
        notes=[n for n in archive.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)]
        charts=[n for n in archive.namelist() if re.search(r'/charts/chart\d+\.xml$',n)]
        assert (len(slides),len(notes),len(charts))==(12,12,4)
        first=''.join(ET.fromstring(archive.read('ppt/slides/slide1.xml')).itertext())
        assert first.index('Laman Mirzayeva')<first.index('Jiayu Tian')
        for name in notes:
            content=''.join(ET.fromstring(archive.read(name)).itertext())
            assert 'Sources' in content and 'Notes' in content and len(content)>100,name
    source=(ROOT/'paper/main.tex').read_text(encoding='utf-8')
    assert source.index('Laman Mirzayeva')<source.index('Jiayu Tian')
    assert source.count('\\newpage')==9


def verify_all_probabilistic_scores():
    from gp_forecasting import probabilistic_metrics
    scores=pd.read_csv(ROOT/'reports/gp/comparison_metrics.csv')
    for model,g in scores.groupby('model'):
        path=(ROOT/f'reports/gp/{model}_test.csv' if model.startswith('gp_') else ROOT/f'reports/test/{model}.csv')
        calculated=pd.DataFrame(probabilistic_metrics(pd.read_csv(path))).set_index('horizon')
        reference=g.set_index('horizon')
        for field in ['rmse','mae','coverage','mean_width','nlpd']:
            np.testing.assert_allclose(calculated[field],reference[field],rtol=1e-9,atol=1e-9,equal_nan=True)
    publication=json.loads((ROOT/'reports/final/summary.json').read_text())
    published=pd.DataFrame(publication['metrics'])
    pd.testing.assert_frame_equal(published[scores.columns],scores,check_dtype=False,atol=1e-9,rtol=1e-9)
    seasonal=pd.read_csv(ROOT/'reports/gp/seasonal_metrics.csv')
    for model,g in seasonal.groupby('model'):
        forecasts=pd.read_csv(ROOT/f'reports/gp/{model}_test.csv',parse_dates=['target'])
        months={'DJF':[12,1,2],'MAM':[3,4,5],'JJA':[6,7,8],'SON':[9,10,11]}
        for season,part in g.groupby('season'):
            calculated=pd.DataFrame(probabilistic_metrics(forecasts[forecasts.target.dt.month.isin(months[season])])).set_index('horizon')
            reference=part.set_index('horizon')
            for field in ['rmse','mae','coverage','mean_width','nlpd']:
                np.testing.assert_allclose(calculated[field],reference[field],rtol=1e-10)


if __name__ == '__main__':
    for check in (verify_hashes,verify_forecasts,verify_notebook,verify_gp_extension,verify_all_probabilistic_scores,verify_current_documents):
        check()
        print(check.__name__, 'passed')
    print('Saved handoff checks passed; these checks do not constitute a course submission or human rehearsal.')
